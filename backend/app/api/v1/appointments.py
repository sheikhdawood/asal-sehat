from datetime import date, time
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo import ASCENDING
from pymongo.database import Database

from app.database import get_db, utc_now, to_time_str, from_time_str
from app.models.appointment import Appointment, PatientQueue, AppointmentStatusHistory
from app.models.patient import PatientIdentity, PatientClinicProfile
from app.models.doctor import Doctor
from app.models.clinic import Clinic
from app.models.user import User
from app.schemas.appointment import AppointmentCreateRequest, AppointmentStatusUpdateRequest
from app.api.deps import get_current_user, get_tenant_clinic

router = APIRouter(prefix="/appointments", tags=["Appointments & Queue"])


@router.get("/")
def list_appointments(
    appointment_date: Optional[date] = Query(None, description="Date filter"),
    doctor_id: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None),
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Database = Depends(get_db)
):
    target_date = (appointment_date or date.today()).isoformat()
    query_filter: dict = {
        "clinic_id": current_clinic.id,
        "appointment_date": target_date
    }
    if doctor_id:
        query_filter["doctor_id"] = doctor_id
    if status_filter:
        query_filter["status"] = status_filter

    appointments = list(
        db[Appointment.COLLECTION_NAME]
        .find(query_filter)
        .sort([("scheduled_start_time", ASCENDING)])
    )

    ident_ids = list({a["patient_identity_id"] for a in appointments})
    profile_ids = list({a["clinic_profile_id"] for a in appointments})
    doctor_ids = list({a["doctor_id"] for a in appointments})

    idents_by_id = {i["id"]: i for i in db[PatientIdentity.COLLECTION_NAME].find({"id": {"$in": ident_ids}})} if ident_ids else {}
    profiles_by_id = {p["id"]: p for p in db[PatientClinicProfile.COLLECTION_NAME].find({"id": {"$in": profile_ids}})} if profile_ids else {}
    doctors_by_id = {d["id"]: d for d in db[Doctor.COLLECTION_NAME].find({"id": {"$in": doctor_ids}})} if doctor_ids else {}
    user_ids = list({d["user_id"] for d in doctors_by_id.values()})
    users_by_id = {u["id"]: u for u in db[User.COLLECTION_NAME].find({"id": {"$in": user_ids}})} if user_ids else {}

    results = []
    for apt in appointments:
        ident = idents_by_id.get(apt["patient_identity_id"])
        clinic_prof = profiles_by_id.get(apt["clinic_profile_id"])
        doc = doctors_by_id.get(apt["doctor_id"])
        doc_user = users_by_id.get(doc["user_id"]) if doc else None
        start_t = from_time_str(apt.get("scheduled_start_time")) or time(10, 0)

        results.append({
            "id": apt["id"],
            "appointment_number": apt["appointment_number"],
            "appointment_date": apt["appointment_date"],
            "scheduled_start_time": start_t.strftime("%I:%M %p"),
            "appointment_type": apt["appointment_type"],
            "status": apt["status"],
            "chief_complaint": apt.get("chief_complaint"),
            "consultation_fee": float(apt["consultation_fee"]),
            "is_paid": apt.get("is_paid", False),
            "patient_identity_id": ident["id"] if ident else apt["patient_identity_id"],
            "patient_name": ident["full_name"] if ident else "N/A",
            "patient_phone": ident["phone_number"] if ident else "N/A",
            "clinic_patient_id": clinic_prof["clinic_patient_id"] if clinic_prof else "N/A",
            "doctor_id": doc["id"] if doc else apt["doctor_id"],
            "doctor_name": doc_user["full_name"] if doc_user else "Doctor",
            "doctor_specialty": doc["specialty"] if doc else "General"
        })

    return results


@router.post("/")
def create_appointment(
    request: AppointmentCreateRequest,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    clinic_profile = db[PatientClinicProfile.COLLECTION_NAME].find_one({
        "patient_identity_id": request.patient_identity_id,
        "clinic_id": current_clinic.id
    })

    if not clinic_profile:
        raise HTTPException(
            status_code=400,
            detail="Patient is not registered in this clinic. Please register the patient profile first."
        )

    try:
        parts = request.scheduled_start_time.split(":")
        start_t = time(int(parts[0]), int(parts[1]))
    except Exception:
        start_t = time(10, 0)

    existing_apt = db[Appointment.COLLECTION_NAME].find_one({
        "doctor_id": request.doctor_id,
        "appointment_date": request.appointment_date.isoformat(),
        "scheduled_start_time": to_time_str(start_t),
        "status": {"$ne": "Cancelled"}
    })

    if existing_apt:
        raise HTTPException(
            status_code=409,
            detail=f"Doctor already has a booking at {request.scheduled_start_time} on this date."
        )

    apt_count = db[Appointment.COLLECTION_NAME].count_documents({"clinic_id": current_clinic.id}) + 1
    apt_number = f"APT-{request.appointment_date.strftime('%Y%m%d')}-{apt_count:04d}"

    appointment = Appointment(
        appointment_number=apt_number,
        clinic_id=current_clinic.id,
        patient_identity_id=request.patient_identity_id,
        clinic_profile_id=clinic_profile["id"],
        doctor_id=request.doctor_id,
        appointment_date=request.appointment_date,
        scheduled_start_time=start_t,
        appointment_type=request.appointment_type,
        status="Scheduled",
        chief_complaint=request.chief_complaint or "Regular Consultation",
        consultation_fee=request.consultation_fee,
        is_paid=False
    )
    db[Appointment.COLLECTION_NAME].insert_one(appointment.to_mongo())

    status_history = AppointmentStatusHistory(
        appointment_id=appointment.id,
        from_status=None,
        to_status="Scheduled",
        changed_by_user_id=current_user.id,
        notes="Appointment booked"
    )
    db[AppointmentStatusHistory.COLLECTION_NAME].insert_one(status_history.to_mongo())

    return {
        "success": True,
        "message": "Appointment created successfully",
        "appointment_id": appointment.id,
        "appointment_number": appointment.appointment_number
    }


@router.post("/{appointment_id}/check-in")
def check_in_patient(
    appointment_id: str,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    apt = db[Appointment.COLLECTION_NAME].find_one({
        "id": appointment_id,
        "clinic_id": current_clinic.id
    })

    if not apt:
        raise HTTPException(status_code=404, detail="Appointment not found")

    old_status = apt["status"]
    db[Appointment.COLLECTION_NAME].update_one(
        {"id": apt["id"]},
        {"$set": {"status": "Waiting", "updated_at": utc_now()}}
    )

    queue_entry = db[PatientQueue.COLLECTION_NAME].find_one({"appointment_id": apt["id"]})
    if not queue_entry:
        count = db[PatientQueue.COLLECTION_NAME].count_documents({
            "clinic_id": current_clinic.id,
            "queue_date": apt["appointment_date"]
        }) + 1

        q_model = PatientQueue(
            clinic_id=current_clinic.id,
            doctor_id=apt["doctor_id"],
            appointment_id=apt["id"],
            token_number=count,
            queue_date=date.fromisoformat(apt["appointment_date"]),
            status="Waiting",
            checked_in_at=utc_now()
        )
        queue_entry = q_model.to_mongo()
        db[PatientQueue.COLLECTION_NAME].insert_one(queue_entry)

    status_history = AppointmentStatusHistory(
        appointment_id=apt["id"],
        from_status=old_status,
        to_status="Waiting",
        changed_by_user_id=current_user.id,
        notes="Patient checked in by Receptionist. Token assigned."
    )
    db[AppointmentStatusHistory.COLLECTION_NAME].insert_one(status_history.to_mongo())

    return {
        "success": True,
        "token_number": queue_entry["token_number"],
        "status": "Waiting"
    }


@router.post("/{appointment_id}/status")
def update_appointment_status(
    appointment_id: str,
    request: AppointmentStatusUpdateRequest,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    apt = db[Appointment.COLLECTION_NAME].find_one({
        "id": appointment_id,
        "clinic_id": current_clinic.id
    })

    if not apt:
        raise HTTPException(status_code=404, detail="Appointment not found")

    old_status = apt["status"]
    db[Appointment.COLLECTION_NAME].update_one(
        {"id": apt["id"]},
        {"$set": {"status": request.status, "updated_at": utc_now()}}
    )

    queue_entry = db[PatientQueue.COLLECTION_NAME].find_one({"appointment_id": apt["id"]})
    if queue_entry:
        q_updates: dict = {}
        if request.status == "In Consultation":
            q_updates = {"status": "In Consultation", "called_at": utc_now()}
        elif request.status == "Completed":
            q_updates = {"status": "Completed", "completed_at": utc_now()}
        elif request.status == "Cancelled":
            q_updates = {"status": "Skipped"}
        if q_updates:
            db[PatientQueue.COLLECTION_NAME].update_one({"id": queue_entry["id"]}, {"$set": q_updates})

    status_history = AppointmentStatusHistory(
        appointment_id=apt["id"],
        from_status=old_status,
        to_status=request.status,
        changed_by_user_id=current_user.id,
        notes=request.notes
    )
    db[AppointmentStatusHistory.COLLECTION_NAME].insert_one(status_history.to_mongo())

    return {
        "success": True,
        "previous_status": old_status,
        "current_status": request.status
    }


@router.get("/queue/live")
def get_live_queue(
    doctor_id: Optional[str] = Query(None),
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Database = Depends(get_db)
):
    today_str = date.today().isoformat()
    q_filter: dict = {"clinic_id": current_clinic.id, "queue_date": today_str}
    if doctor_id:
        q_filter["doctor_id"] = doctor_id

    queue_items = list(
        db[PatientQueue.COLLECTION_NAME]
        .find(q_filter)
        .sort([("token_number", ASCENDING)])
    )

    apt_ids = [item["appointment_id"] for item in queue_items]
    apts_by_id = {a["id"]: a for a in db[Appointment.COLLECTION_NAME].find({"id": {"$in": apt_ids}})} if apt_ids else {}

    ident_ids = list({a["patient_identity_id"] for a in apts_by_id.values()})
    prof_ids = list({a["clinic_profile_id"] for a in apts_by_id.values()})
    doc_ids = list({a["doctor_id"] for a in apts_by_id.values()})

    idents_by_id = {i["id"]: i for i in db[PatientIdentity.COLLECTION_NAME].find({"id": {"$in": ident_ids}})} if ident_ids else {}
    profs_by_id = {p["id"]: p for p in db[PatientClinicProfile.COLLECTION_NAME].find({"id": {"$in": prof_ids}})} if prof_ids else {}
    docs_by_id = {d["id"]: d for d in db[Doctor.COLLECTION_NAME].find({"id": {"$in": doc_ids}})} if doc_ids else {}
    user_ids = list({d["user_id"] for d in docs_by_id.values()})
    users_by_id = {u["id"]: u for u in db[User.COLLECTION_NAME].find({"id": {"$in": user_ids}})} if user_ids else {}

    results = []
    for item in queue_items:
        apt = apts_by_id.get(item["appointment_id"])
        ident = idents_by_id.get(apt["patient_identity_id"]) if apt else None
        clinic_prof = profs_by_id.get(apt["clinic_profile_id"]) if apt else None
        doc = docs_by_id.get(apt["doctor_id"]) if apt else None
        doc_user = users_by_id.get(doc["user_id"]) if doc else None

        results.append({
            "queue_id": item["id"],
            "token_number": item["token_number"],
            "queue_status": item["status"],
            "appointment_id": apt["id"] if apt else None,
            "appointment_number": apt["appointment_number"] if apt else None,
            "patient_name": ident["full_name"] if ident else "N/A",
            "clinic_patient_id": clinic_prof["clinic_patient_id"] if clinic_prof else "N/A",
            "doctor_name": doc_user["full_name"] if doc_user else "Doctor",
            "appointment_type": apt["appointment_type"] if apt else "Walk-in",
            "checked_in_at": item["checked_in_at"].strftime("%I:%M %p")
        })

    return results
