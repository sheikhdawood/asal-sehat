from datetime import datetime, date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import get_db
from app.models.patient import PatientIdentity, PatientClinicProfile
from app.models.clinic import Clinic, ClinicSettings
from app.models.doctor import Doctor, DoctorClinicAssociation
from app.models.appointment import Appointment, PatientQueue, AppointmentStatusHistory
from app.models.notification import SMSLog
from app.models.user import User, Role, UserRole
from app.core.security import get_password_hash
from app.schemas.patient import PatientRegisterRequest, PatientDetailResponse, PatientClinicProfileResponse
from app.api.deps import get_current_user, get_tenant_clinic

router = APIRouter(prefix="/patients", tags=["Patients"])

@router.get("/check-phone/{phone_number}")
def check_phone_number(
    phone_number: str,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Session = Depends(get_db)
):
    """
    Receptionist workflow step 1 & 2:
    Check if a patient already has a unified ASAL SEHAT account and whether they are registered at this clinic.
    """
    clean_phone = phone_number.strip().replace(" ", "").replace("-", "")
    if clean_phone.startswith("+91"):
        clean_phone = clean_phone[3:]
        
    identity = db.query(PatientIdentity).filter(PatientIdentity.phone_number == clean_phone).first()
    if not identity:
        return {"exists_globally": False, "exists_in_clinic": False}

    clinic_profile = db.query(PatientClinicProfile).filter(
        PatientClinicProfile.patient_identity_id == identity.id,
        PatientClinicProfile.clinic_id == current_clinic.id
    ).first()

    return {
        "exists_globally": True,
        "exists_in_clinic": clinic_profile is not None,
        "global_patient_id": identity.global_patient_id,
        "full_name": identity.full_name,
        "phone_number": identity.phone_number,
        "date_of_birth": identity.date_of_birth.isoformat() if identity.date_of_birth else None,
        "gender": identity.gender,
        "clinic_patient_id": clinic_profile.clinic_patient_id if clinic_profile else None,
        "outstanding_balance": clinic_profile.outstanding_balance if clinic_profile else 0
    }

@router.post("/register")
def register_patient(
    request: PatientRegisterRequest,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Receptionist Full Registration Workflow:
    Creates or reuses Unified Patient Identity, creates Clinic Profile with unique Clinic Patient ID,
    queues SMS, and optionally creates instant walk-in/scheduled appointment.
    """
    clean_phone = request.phone_number.strip().replace(" ", "").replace("-", "")
    if clean_phone.startswith("+91"):
        clean_phone = clean_phone[3:]

    # 1. Check or create Unified Patient Identity
    identity = db.query(PatientIdentity).filter(PatientIdentity.phone_number == clean_phone).first()
    is_new_global = False
    if not identity:
        is_new_global = True
        # Generate global identity ID: AS-PAT-XXXXXX
        count_global = db.query(PatientIdentity).count() + 1
        global_id = f"AS-PAT-{count_global:06d}"
        
        # Also create a patient User account so they can log into the Patient Mobile App
        user = db.query(User).filter(User.phone_number == clean_phone).first()
        if not user:
            user = User(
                phone_number=clean_phone,
                hashed_password=get_password_hash("patient@123"),
                full_name=request.full_name,
                email=request.email,
                user_type="patient",
                is_active=True,
                is_verified=True
            )
            db.add(user)
            db.flush()
            
            patient_role = db.query(Role).filter(Role.name == "Patient").first()
            if patient_role:
                db.add(UserRole(user_id=user.id, role_id=patient_role.id))

        identity = PatientIdentity(
            user_id=user.id,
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
        db.add(identity)
        db.flush()

    # 2. Check if Clinic Patient Profile already exists in this clinic
    clinic_profile = db.query(PatientClinicProfile).filter(
        PatientClinicProfile.patient_identity_id == identity.id,
        PatientClinicProfile.clinic_id == current_clinic.id
    ).first()

    is_new_clinic = False
    if not clinic_profile:
        is_new_clinic = True
        # Generate clinic-specific patient ID using clinic prefix & counter
        settings = db.query(ClinicSettings).filter(ClinicSettings.clinic_id == current_clinic.id).first()
        prefix = settings.patient_id_prefix if settings else f"{current_clinic.registration_code}-"
        counter = (settings.current_patient_counter + 1) if settings else (db.query(PatientClinicProfile).filter(PatientClinicProfile.clinic_id == current_clinic.id).count() + 101)
        
        if settings:
            settings.current_patient_counter = counter

        clinic_patient_id = f"{prefix}{counter:05d}"

        clinic_profile = PatientClinicProfile(
            clinic_id=current_clinic.id,
            patient_identity_id=identity.id,
            clinic_patient_id=clinic_patient_id,
            file_number=request.file_number or f"FILE-{counter}",
            outstanding_balance=0,
            registered_at=datetime.utcnow()
        )
        db.add(clinic_profile)
        db.flush()

    # 3. Trigger SMS notification with DLT compliance
    sms_text = (
        f"Welcome to ASAL SEHAT. Your registration at {current_clinic.name} is complete. "
        f"Patient ID: {clinic_profile.clinic_patient_id}. "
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
    db.add(sms_log)

    # 4. If auto_create_appointment was selected by the receptionist
    created_appointment = None
    if request.auto_create_appointment and request.doctor_id:
        doc = db.query(Doctor).filter(Doctor.id == request.doctor_id).first()
        doc_assoc = db.query(DoctorClinicAssociation).filter(
            DoctorClinicAssociation.clinic_id == current_clinic.id,
            DoctorClinicAssociation.doctor_id == request.doctor_id
        ).first()
        fee = float(doc_assoc.consultation_fee) if doc_assoc else 500.0

        apt_count = db.query(Appointment).filter(Appointment.clinic_id == current_clinic.id).count() + 1
        apt_number = f"APT-{date.today().strftime('%Y%m%d')}-{apt_count:04d}"

        appointment = Appointment(
            appointment_number=apt_number,
            clinic_id=current_clinic.id,
            patient_identity_id=identity.id,
            clinic_profile_id=clinic_profile.id,
            doctor_id=request.doctor_id,
            appointment_date=date.today(),
            scheduled_start_time=datetime.now().time(),
            appointment_type="Walk-in",
            status="Waiting",
            chief_complaint=request.initial_complaint or "General Checkup",
            consultation_fee=fee,
            is_paid=False
        )
        db.add(appointment)
        db.flush()

        # Add to live queue
        queue_count = db.query(PatientQueue).filter(
            PatientQueue.clinic_id == current_clinic.id,
            PatientQueue.queue_date == date.today()
        ).count() + 1

        queue_item = PatientQueue(
            clinic_id=current_clinic.id,
            doctor_id=request.doctor_id,
            appointment_id=appointment.id,
            token_number=queue_count,
            queue_date=date.today(),
            status="Waiting"
        )
        db.add(queue_item)

        status_history = AppointmentStatusHistory(
            appointment_id=appointment.id,
            from_status="Scheduled",
            to_status="Waiting",
            changed_by_user_id=current_user.id,
            notes="Walk-in registered by Receptionist"
        )
        db.add(status_history)
        created_appointment = {
            "appointment_id": appointment.id,
            "appointment_number": appointment.appointment_number,
            "token_number": queue_count,
            "status": "Waiting"
        }

    db.commit()

    return {
        "success": True,
        "message": "Patient registered successfully",
        "global_patient_id": identity.global_patient_id,
        "clinic_patient_id": clinic_profile.clinic_patient_id,
        "file_number": clinic_profile.file_number,
        "patient_identity_id": identity.id,
        "clinic_profile_id": clinic_profile.id,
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
    db: Session = Depends(get_db)
):
    """
    Receptionist table view of registered patients at current clinic.
    """
    q = db.query(PatientClinicProfile).join(PatientIdentity).filter(
        PatientClinicProfile.clinic_id == current_clinic.id
    )

    if query:
        search_filter = or_(
            PatientIdentity.full_name.ilike(f"%{query}%"),
            PatientIdentity.phone_number.ilike(f"%{query}%"),
            PatientClinicProfile.clinic_patient_id.ilike(f"%{query}%"),
            PatientClinicProfile.file_number.ilike(f"%{query}%")
        )
        q = q.filter(search_filter)

    profiles = q.order_by(PatientClinicProfile.registered_at.desc()).offset(offset).limit(limit).all()

    results = []
    for p in profiles:
        ident = p.patient_identity
        # Calculate age
        age = None
        if ident.date_of_birth:
            today = date.today()
            age = today.year - ident.date_of_birth.year - (
                (today.month, today.day) < (ident.date_of_birth.month, ident.date_of_birth.day)
            )

        results.append({
            "clinic_profile_id": p.id,
            "patient_identity_id": ident.id,
            "global_patient_id": ident.global_patient_id,
            "clinic_patient_id": p.clinic_patient_id,
            "file_number": p.file_number or f"FILE-{p.clinic_patient_id[-5:]}",
            "patient_name": ident.full_name,
            "phone_number": ident.phone_number,
            "age": age,
            "gender": ident.gender,
            "city": ident.city,
            "outstanding_balance": p.outstanding_balance,
            "registered_at": p.registered_at.strftime("%Y-%m-%d")
        })

    return {
        "total": len(results),
        "patients": results
    }

@router.get("/{patient_identity_id}")
def get_patient_detail(
    patient_identity_id: str,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Session = Depends(get_db)
):
    ident = db.query(PatientIdentity).filter(PatientIdentity.id == patient_identity_id).first()
    if not ident:
        raise HTTPException(status_code=404, detail="Patient identity not found")

    clinic_profile = db.query(PatientClinicProfile).filter(
        PatientClinicProfile.patient_identity_id == ident.id,
        PatientClinicProfile.clinic_id == current_clinic.id
    ).first()

    # Count how many other clinics this patient has visited
    other_profiles_count = db.query(PatientClinicProfile).filter(
        PatientClinicProfile.patient_identity_id == ident.id,
        PatientClinicProfile.clinic_id != current_clinic.id
    ).count()

    return {
        "patient_identity_id": ident.id,
        "global_patient_id": ident.global_patient_id,
        "full_name": ident.full_name,
        "phone_number": ident.phone_number,
        "email": ident.email,
        "date_of_birth": ident.date_of_birth.isoformat() if ident.date_of_birth else None,
        "gender": ident.gender,
        "blood_group": ident.blood_group,
        "address": ident.address,
        "city": ident.city,
        "clinic_patient_id": clinic_profile.clinic_patient_id if clinic_profile else None,
        "file_number": clinic_profile.file_number if clinic_profile else None,
        "outstanding_balance": clinic_profile.outstanding_balance if clinic_profile else 0,
        "registered_at": clinic_profile.registered_at.strftime("%Y-%m-%d") if clinic_profile else None,
        "other_clinic_profiles_count": other_profiles_count
    }

