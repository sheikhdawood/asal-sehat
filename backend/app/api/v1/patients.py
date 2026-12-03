import re
from datetime import datetime, date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo import DESCENDING, ReturnDocument
from pymongo.database import Database

from app.database import get_db, utc_now, from_date_str
from app.models.patient import PatientIdentity, PatientClinicProfile
from app.models.clinic import Clinic, ClinicSettings
from app.models.doctor import DoctorClinicAssociation
from app.models.appointment import Appointment, PatientQueue, AppointmentStatusHistory
from app.models.notification import SMSLog
from app.models.user import User, Role, UserRole
from app.core.security import get_password_hash
from app.schemas.patient import PatientRegisterRequest
from app.api.deps import get_current_user, get_tenant_clinic

router = APIRouter(prefix="/patients", tags=["Patients"])


def _clean_phone(phone: str) -> str:
    clean = phone.strip().replace(" ", "").replace("-", "")
    if clean.startswith("+91"):
        clean = clean[3:]
    return clean


@router.get("/check-phone/{phone_number}")
def check_phone_number(
    phone_number: str,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Database = Depends(get_db)
):
    clean_phone = _clean_phone(phone_number)
    identity = db[PatientIdentity.COLLECTION_NAME].find_one({"phone_number": clean_phone})
    if not identity:
        return {"exists_globally": False, "exists_in_clinic": False}

    clinic_profile = db[PatientClinicProfile.COLLECTION_NAME].find_one({
        "patient_identity_id": identity["id"],
        "clinic_id": current_clinic.id
    })

    dob = from_date_str(identity.get("date_of_birth"))
    return {
        "exists_globally": True,
        "exists_in_clinic": clinic_profile is not None,
        "global_patient_id": identity["global_patient_id"],
        "full_name": identity["full_name"],
        "phone_number": identity["phone_number"],
        "date_of_birth": dob.isoformat() if dob else None,
        "gender": identity.get("gender"),
        "clinic_patient_id": clinic_profile["clinic_patient_id"] if clinic_profile else None,
        "outstanding_balance": clinic_profile["outstanding_balance"] if clinic_profile else 0
    }


@router.post("/register")
def register_patient(
    request: PatientRegisterRequest,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    clean_phone = _clean_phone(request.phone_number)

    ident_doc = db[PatientIdentity.COLLECTION_NAME].find_one({"phone_number": clean_phone})
    is_new_global = False
    if not ident_doc:
        is_new_global = True
        count_global = db[PatientIdentity.COLLECTION_NAME].count_documents({}) + 1
        global_id = f"AS-PAT-{count_global:06d}"

        user_doc = db[User.COLLECTION_NAME].find_one({"phone_number": clean_phone})
        if not user_doc:
            new_user = User(
                phone_number=clean_phone,
                hashed_password=get_password_hash("patient@123"),
                full_name=request.full_name,
                email=request.email,
                user_type="patient",
                is_active=True,
                is_verified=True
            )
            user_doc = new_user.to_mongo()
            db[User.COLLECTION_NAME].insert_one(user_doc)

            patient_role = db[Role.COLLECTION_NAME].find_one({"name": "Patient"})
            if patient_role:
                db[UserRole.COLLECTION_NAME].insert_one(
                    UserRole(user_id=new_user.id, role_id=patient_role["id"]).to_mongo()
                )

        identity = PatientIdentity(
            user_id=user_doc["id"],
            global_patient_id=global_id,
            full_name=request.full_name,
            phone_number=clean_phone,
            email=request.email,
            date_of_birth=request.date_of_birth,
            gender=request.gender,
            blood_group=request.blood_group,
            address=request.address,
            city=request.city or "Srinagar",
            emergency_contact_name=request.emergency_contact_name,
            emergency_contact_phone=request.emergency_contact_phone
        )
        ident_doc = identity.to_mongo()
        db[PatientIdentity.COLLECTION_NAME].insert_one(ident_doc)

    clinic_profile = db[PatientClinicProfile.COLLECTION_NAME].find_one({
        "patient_identity_id": ident_doc["id"],
        "clinic_id": current_clinic.id
    })

    is_new_clinic = False
    if not clinic_profile:
        is_new_clinic = True
        updated_settings = db[ClinicSettings.COLLECTION_NAME].find_one_and_update(
            {"clinic_id": current_clinic.id},
            {"$inc": {"current_patient_counter": 1}},
            return_document=ReturnDocument.AFTER
        )
        if updated_settings:
            prefix = updated_settings.get("patient_id_prefix") or f"{current_clinic.registration_code}-"
            counter = updated_settings["current_patient_counter"]
        else:
            prefix = f"{current_clinic.registration_code}-"
            counter = db[PatientClinicProfile.COLLECTION_NAME].count_documents({"clinic_id": current_clinic.id}) + 101

        clinic_patient_id = f"{prefix}{counter:05d}"

        profile_model = PatientClinicProfile(
            clinic_id=current_clinic.id,
            patient_identity_id=ident_doc["id"],
            clinic_patient_id=clinic_patient_id,
            file_number=request.file_number or f"FILE-{counter}",
            outstanding_balance=0,
            registered_at=utc_now()
        )
        clinic_profile = profile_model.to_mongo()
        db[PatientClinicProfile.COLLECTION_NAME].insert_one(clinic_profile)

    sms_text = (
        f"Welcome to ASAL SEHAT. Your registration at {current_clinic.name} is complete. "
        f"Patient ID: {clinic_profile['clinic_patient_id']}. "
        f"Download the ASAL SEHAT app to manage appointments and access authorized medical records."
    )
    sms_log = SMSLog(
        clinic_id=current_clinic.id,
        recipient_phone=clean_phone,
        template_name="PATIENT_WELCOME_REGISTRATION",
        dlt_template_id="DLT-ASAL-REG-01",
        message_content=sms_text,
        provider="MOCK_DLT",
        delivery_status="DELIVERED"
    )
    db[SMSLog.COLLECTION_NAME].insert_one(sms_log.to_mongo())

    created_appointment = None
    if request.auto_create_appointment and request.doctor_id:
        doc_assoc = db[DoctorClinicAssociation.COLLECTION_NAME].find_one({
            "clinic_id": current_clinic.id,
            "doctor_id": request.doctor_id
        })
        fee = float(doc_assoc["consultation_fee"]) if doc_assoc else 500.0

        apt_count = db[Appointment.COLLECTION_NAME].count_documents({"clinic_id": current_clinic.id}) + 1
        apt_number = f"APT-{date.today().strftime('%Y%m%d')}-{apt_count:04d}"

        appointment = Appointment(
            appointment_number=apt_number,
            clinic_id=current_clinic.id,
            patient_identity_id=ident_doc["id"],
            clinic_profile_id=clinic_profile["id"],
            doctor_id=request.doctor_id,
            appointment_date=date.today(),
            scheduled_start_time=datetime.now().time(),
            appointment_type="Walk-in",
            status="Waiting",
            chief_complaint=request.initial_complaint or "General Checkup",
            consultation_fee=fee,
            is_paid=False
        )
        db[Appointment.COLLECTION_NAME].insert_one(appointment.to_mongo())

        queue_count = db[PatientQueue.COLLECTION_NAME].count_documents({
            "clinic_id": current_clinic.id,
            "queue_date": date.today().isoformat()
        }) + 1

        queue_item = PatientQueue(
            clinic_id=current_clinic.id,
            doctor_id=request.doctor_id,
            appointment_id=appointment.id,
            token_number=queue_count,
            queue_date=date.today(),
            status="Waiting"
        )
        db[PatientQueue.COLLECTION_NAME].insert_one(queue_item.to_mongo())

        status_history = AppointmentStatusHistory(
            appointment_id=appointment.id,
            from_status="Scheduled",
            to_status="Waiting",
            changed_by_user_id=current_user.id,
            notes="Walk-in registered by Receptionist"
        )
        db[AppointmentStatusHistory.COLLECTION_NAME].insert_one(status_history.to_mongo())

        created_appointment = {
            "appointment_id": appointment.id,
            "appointment_number": appointment.appointment_number,
            "token_number": queue_count,
            "status": "Waiting"
        }

    return {
        "success": True,
        "message": "Patient registered successfully",
        "global_patient_id": ident_doc["global_patient_id"],
        "clinic_patient_id": clinic_profile["clinic_patient_id"],
        "file_number": clinic_profile.get("file_number"),
        "patient_identity_id": ident_doc["id"],
        "clinic_profile_id": clinic_profile["id"],
        "is_new_global": is_new_global,
        "is_new_clinic": is_new_clinic,
        "sms_status": "DELIVERED",
        "appointment": created_appointment
    }


@router.get("/")
def list_clinic_patients(
    query: Optional[str] = Query(None, description="Search by name, phone or clinic ID"),
    limit: int = 50,
    offset: int = 0,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Database = Depends(get_db)
):
    profile_filter: dict = {"clinic_id": current_clinic.id}
    if query:
        regex = {"$regex": re.escape(query), "$options": "i"}
        matching_idents = [
            d["id"]
            for d in db[PatientIdentity.COLLECTION_NAME].find(
                {"$or": [{"full_name": regex}, {"phone_number": regex}]},
                {"id": 1}
            )
        ]
        profile_filter["$or"] = [
            {"clinic_patient_id": regex},
            {"file_number": regex},
            {"patient_identity_id": {"$in": matching_idents}},
        ]

    profiles = list(
        db[PatientClinicProfile.COLLECTION_NAME]
        .find(profile_filter)
        .sort([("registered_at", DESCENDING)])
        .skip(offset)
        .limit(limit)
    )

    ident_ids = [p["patient_identity_id"] for p in profiles]
    idents_by_id = {
        i["id"]: i
        for i in db[PatientIdentity.COLLECTION_NAME].find({"id": {"$in": ident_ids}})
    } if ident_ids else {}

    results = []
    today = date.today()
    for p in profiles:
        ident = idents_by_id.get(p["patient_identity_id"])
        if not ident:
            continue
        dob = from_date_str(ident.get("date_of_birth"))
        age = None
        if dob:
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

        reg_at = p.get("registered_at") or datetime.utcnow()
        results.append({
            "clinic_profile_id": p["id"],
            "patient_identity_id": ident["id"],
            "global_patient_id": ident["global_patient_id"],
            "clinic_patient_id": p["clinic_patient_id"],
            "file_number": p.get("file_number") or f"FILE-{p['clinic_patient_id'][-5:]}",
            "patient_name": ident["full_name"],
            "phone_number": ident["phone_number"],
            "age": age,
            "gender": ident.get("gender"),
            "city": ident.get("city"),
            "outstanding_balance": p.get("outstanding_balance", 0),
            "registered_at": reg_at.strftime("%Y-%m-%d")
        })

    return {
        "total": len(results),
        "patients": results
    }


@router.get("/{patient_identity_id}")
def get_patient_detail(
    patient_identity_id: str,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Database = Depends(get_db)
):
    ident = db[PatientIdentity.COLLECTION_NAME].find_one({"id": patient_identity_id})
    if not ident:
        raise HTTPException(status_code=404, detail="Patient identity not found")

    clinic_profile = db[PatientClinicProfile.COLLECTION_NAME].find_one({
        "patient_identity_id": ident["id"],
        "clinic_id": current_clinic.id
    })

    other_profiles_count = db[PatientClinicProfile.COLLECTION_NAME].count_documents({
        "patient_identity_id": ident["id"],
        "clinic_id": {"$ne": current_clinic.id}
    })

    dob = from_date_str(ident.get("date_of_birth"))
    reg_at = clinic_profile.get("registered_at") if clinic_profile else None
    return {
        "patient_identity_id": ident["id"],
        "global_patient_id": ident["global_patient_id"],
        "full_name": ident["full_name"],
        "phone_number": ident["phone_number"],
        "email": ident.get("email"),
        "date_of_birth": dob.isoformat() if dob else None,
        "gender": ident.get("gender"),
        "blood_group": ident.get("blood_group"),
        "address": ident.get("address"),
        "city": ident.get("city"),
        "clinic_patient_id": clinic_profile["clinic_patient_id"] if clinic_profile else None,
        "file_number": clinic_profile.get("file_number") if clinic_profile else None,
        "outstanding_balance": clinic_profile.get("outstanding_balance", 0) if clinic_profile else 0,
        "registered_at": reg_at.strftime("%Y-%m-%d") if reg_at else None,
        "other_clinic_profiles_count": other_profiles_count
    }
