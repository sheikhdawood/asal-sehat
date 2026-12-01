from datetime import datetime, date, time
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.appointment import Appointment, PatientQueue, AppointmentStatusHistory
from app.models.patient import PatientIdentity, PatientClinicProfile
from app.models.doctor import Doctor, DoctorClinicAssociation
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
    db: Session = Depends(get_db)
):
    target_date = appointment_date or date.today()
    q = db.query(Appointment).filter(
        Appointment.clinic_id == current_clinic.id,
        Appointment.appointment_date == target_date
    )

    if doctor_id:
        q = q.filter(Appointment.doctor_id == doctor_id)
    if status_filter:
        q = q.filter(Appointment.status == status_filter)

    appointments = q.order_by(Appointment.scheduled_start_time.asc()).all()

    results = []
    for apt in appointments:
        ident = apt.patient_identity
        clinic_prof = apt.clinic_profile
        doc = apt.doctor
        results.append({
            "id": apt.id,
            "appointment_number": apt.appointment_number,
            "appointment_date": apt.appointment_date.isoformat(),
            "scheduled_start_time": apt.scheduled_start_time.strftime("%I:%M %p"),
            "appointment_type": apt.appointment_type,
            "status": apt.status,
            "chief_complaint": apt.chief_complaint,
            "consultation_fee": float(apt.consultation_fee),
            "is_paid": apt.is_paid,
            "patient_identity_id": ident.id,
            "patient_name": ident.full_name,
            "patient_phone": ident.phone_number,
            "clinic_patient_id": clinic_prof.clinic_patient_id if clinic_prof else "N/A",
            "doctor_id": doc.id,
            "doctor_name": doc.user.full_name if doc.user else "Doctor",
            "doctor_specialty": doc.specialty
        })

    return results

@router.post("/")
def create_appointment(
    request: AppointmentCreateRequest,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify clinic profile exists
    clinic_profile = db.query(PatientClinicProfile).filter(
        PatientClinicProfile.patient_identity_id == request.patient_identity_id,
        PatientClinicProfile.clinic_id == current_clinic.id
    ).first()

    if not clinic_profile:
        raise HTTPException(
            status_code=400,
            detail="Patient is not registered in this clinic. Please register the patient profile first."
        )

    # Parse time
    try:
        parts = request.scheduled_start_time.split(":")
        start_t = time(int(parts[0]), int(parts[1]))
    except Exception:
        start_t = time(10, 0)

    # Check for overlapping appointment with the same doctor
    existing_apt = db.query(Appointment).filter(
        Appointment.doctor_id == request.doctor_id,
        Appointment.appointment_date == request.appointment_date,
        Appointment.scheduled_start_time == start_t,
        Appointment.status.notin_(["Cancelled"])
    ).first()

    if existing_apt:
        raise HTTPException(
            status_code=409,
            detail=f"Doctor already has a booking at {request.scheduled_start_time} on this date."
        )

    apt_count = db.query(Appointment).filter(Appointment.clinic_id == current_clinic.id).count() + 1
    apt_number = f"APT-{request.appointment_date.strftime('%Y%m%d')}-{apt_count:04d}"

    appointment = Appointment(
        appointment_number=apt_number,
        clinic_id=current_clinic.id,
        patient_identity_id=request.patient_identity_id,
        clinic_profile_id=clinic_profile.id,
        doctor_id=request.doctor_id,
        appointment_date=request.appointment_date,
        scheduled_start_time=start_t,
        appointment_type=request.appointment_type,
        status="Scheduled",
        chief_complaint=request.chief_complaint or "Regular Consultation",
        consultation_fee=request.consultation_fee,
        is_paid=False
    )
    db.add(appointment)
    db.flush()

    status_history = AppointmentStatusHistory(
        appointment_id=appointment.id,
        from_status=None,
        to_status="Scheduled",
        changed_by_user_id=current_user.id,
        notes="Appointment booked"
    )
    db.add(status_history)
    db.commit()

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
    db: Session = Depends(get_db)
):
    apt = db.query(Appointment).filter(
        Appointment.id == appointment_id,
        Appointment.clinic_id == current_clinic.id
    ).first()

    if not apt:
        raise HTTPException(status_code=404, detail="Appointment not found")

    old_status = apt.status
    apt.status = "Waiting"

    # Assign queue token if not already assigned
    queue_entry = db.query(PatientQueue).filter(PatientQueue.appointment_id == apt.id).first()
    if not queue_entry:
        count = db.query(PatientQueue).filter(
            PatientQueue.clinic_id == current_clinic.id,
            PatientQueue.queue_date == apt.appointment_date
        ).count() + 1

        queue_entry = PatientQueue(
            clinic_id=current_clinic.id,
            doctor_id=apt.doctor_id,
            appointment_id=apt.id,
            token_number=count,
            queue_date=apt.appointment_date,
            status="Waiting",
            checked_in_at=datetime.utcnow()
        )
        db.add(queue_entry)

    status_history = AppointmentStatusHistory(
        appointment_id=apt.id,
        from_status=old_status,
        to_status="Waiting",
        changed_by_user_id=current_user.id,
        notes="Patient checked in by Receptionist. Token assigned."
    )
    db.add(status_history)
    db.commit()

    return {
        "success": True,
        "token_number": queue_entry.token_number,
        "status": "Waiting"
    }

@router.post("/{appointment_id}/status")
def update_appointment_status(
    appointment_id: str,
    request: AppointmentStatusUpdateRequest,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    apt = db.query(Appointment).filter(
        Appointment.id == appointment_id,
        Appointment.clinic_id == current_clinic.id
    ).first()

    if not apt:
        raise HTTPException(status_code=404, detail="Appointment not found")

    old_status = apt.status
    apt.status = request.status

    # Also update queue entry if exists
    queue_entry = db.query(PatientQueue).filter(PatientQueue.appointment_id == apt.id).first()
    if queue_entry:
        if request.status == "In Consultation":
            queue_entry.status = "In Consultation"
            queue_entry.called_at = datetime.utcnow()
        elif request.status == "Completed":
            queue_entry.status = "Completed"
            queue_entry.completed_at = datetime.utcnow()
        elif request.status == "Cancelled":
            queue_entry.status = "Skipped"

    status_history = AppointmentStatusHistory(
        appointment_id=apt.id,
        from_status=old_status,
        to_status=request.status,
        changed_by_user_id=current_user.id,
        notes=request.notes
    )
    db.add(status_history)
    db.commit()

    return {
        "success": True,
        "previous_status": old_status,
        "current_status": apt.status
    }

@router.get("/queue/live")
def get_live_queue(
    doctor_id: Optional[str] = Query(None),
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Session = Depends(get_db)
):
    today = date.today()
    q = db.query(PatientQueue).filter(
        PatientQueue.clinic_id == current_clinic.id,
        PatientQueue.queue_date == today
    )
    if doctor_id:
        q = q.filter(PatientQueue.doctor_id == doctor_id)

    queue_items = q.order_by(PatientQueue.token_number.asc()).all()

    results = []
    for item in queue_items:
        apt = item.appointment
        ident = apt.patient_identity if apt else None
        clinic_prof = apt.clinic_profile if apt else None
        doc = apt.doctor if apt else None

        results.append({
            "queue_id": item.id,
            "token_number": item.token_number,
            "queue_status": item.status,
            "appointment_id": apt.id if apt else None,
            "appointment_number": apt.appointment_number if apt else None,
            "patient_name": ident.full_name if ident else "N/A",
            "clinic_patient_id": clinic_prof.clinic_patient_id if clinic_prof else "N/A",
            "doctor_name": doc.user.full_name if doc and doc.user else "Doctor",
            "appointment_type": apt.appointment_type if apt else "Walk-in",
            "checked_in_at": item.checked_in_at.strftime("%I:%M %p")
        })

    return results

