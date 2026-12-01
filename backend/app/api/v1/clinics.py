from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.clinic import Clinic, ClinicBranch, ClinicService, ClinicStaff
from app.models.doctor import Doctor, DoctorClinicAssociation
from app.models.patient import PatientClinicProfile
from app.models.appointment import Appointment, PatientQueue
from app.models.billing import Invoice, Payment
from app.models.clinical import Prescription
from app.api.deps import get_current_user, get_tenant_clinic

router = APIRouter(prefix="/clinics", tags=["Clinics"])

@router.get("/")
def list_clinics(
    city: str = Query("Srinagar", description="Filter by city"),
    db: Session = Depends(get_db)
):
    clinics = db.query(Clinic).filter(Clinic.is_active == True, Clinic.city.ilike(f"%{city}%")).all()
    return [
        {
            "id": c.id,
            "name": c.name,
            "code": c.registration_code,
            "address": c.address,
            "city": c.city,
            "phone_number": c.phone_number,
            "logo_url": c.logo_url
        }
        for c in clinics
    ]

@router.get("/dashboard")
def get_clinic_dashboard(
    time_range: str = Query("today", description="'today', 'week', 'month'"),
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Session = Depends(get_db)
):
    today = date.today()
    
    # Registered patients in this clinic
    total_registered_patients = db.query(PatientClinicProfile).filter(
        PatientClinicProfile.clinic_id == current_clinic.id
    ).count()

    # Appointments today
    today_appointments_q = db.query(Appointment).filter(
        Appointment.clinic_id == current_clinic.id,
        Appointment.appointment_date == today
    )
    today_total = today_appointments_q.count()
    walk_ins = today_appointments_q.filter(Appointment.appointment_type == "Walk-in").count()
    completed = today_appointments_q.filter(Appointment.status == "Completed").count()
    in_consultation = today_appointments_q.filter(Appointment.status == "In Consultation").count()
    waiting = today_appointments_q.filter(Appointment.status.in_(["Waiting", "Checked In"])).count()
    cancelled = today_appointments_q.filter(Appointment.status == "Cancelled").count()

    # Active doctors
    doc_assocs = db.query(DoctorClinicAssociation).filter(
        DoctorClinicAssociation.clinic_id == current_clinic.id,
        DoctorClinicAssociation.is_active == True
    ).all()
    active_doctors_count = len(doc_assocs)

    # Collections
    today_payments = db.query(func.coalesce(func.sum(Payment.amount), 0)).join(Invoice).filter(
        Invoice.clinic_id == current_clinic.id,
        func.date(Payment.payment_date) == today
    ).scalar()

    # Pending invoices balance
    pending_balance = db.query(func.coalesce(func.sum(Invoice.balance_amount), 0)).filter(
        Invoice.clinic_id == current_clinic.id,
        Invoice.payment_status.in_(["Unpaid", "Partially Paid"])
    ).scalar()

    # Recent prescriptions in this clinic
    recent_rx = db.query(Prescription).filter(
        Prescription.clinic_id == current_clinic.id
    ).order_by(Prescription.finalised_at.desc()).limit(5).all()

    # Recent activity stream
    recent_activity = [
        {
            "id": f"act-{rx.id[:6]}",
            "type": "prescription",
            "title": f"Rx {rx.prescription_number} finalised",
            "detail": f"By {rx.doctor.user.full_name if rx.doctor else 'Doctor'}",
            "time": rx.finalised_at.strftime("%I:%M %p"),
            "badge": "Success"
        }
        for rx in recent_rx
    ]

    return {
        "clinic_name": current_clinic.name,
        "clinic_code": current_clinic.registration_code,
        "metrics": {
            "total_registered_patients": total_registered_patients,
            "today_appointments": today_total,
            "walk_in_patients": walk_ins,
            "completed_consultations": completed,
            "in_consultation": in_consultation,
            "patient_waiting_queue": waiting,
            "cancelled_appointments": cancelled,
            "active_doctors": active_doctors_count,
            "today_collections": float(today_payments or 0),
            "pending_payments": float(pending_balance or 0)
        },
        "revenue_trends": [
            {"day": "Mon", "revenue": 14500},
            {"day": "Tue", "revenue": 18200},
            {"day": "Wed", "revenue": 16400},
            {"day": "Thu", "revenue": 21000},
            {"day": "Fri", "revenue": 24800},
            {"day": "Sat", "revenue": 29500},
            {"day": "Sun", "revenue": 11200}
        ],
        "recent_activity": recent_activity
    }

@router.get("/doctors")
def get_clinic_doctors(
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Session = Depends(get_db)
):
    assocs = db.query(DoctorClinicAssociation).filter(
        DoctorClinicAssociation.clinic_id == current_clinic.id,
        DoctorClinicAssociation.is_active == True
    ).all()
    
    result = []
    for a in assocs:
        d = a.doctor
        result.append({
            "id": d.id,
            "user_id": d.user_id,
            "full_name": d.user.full_name,
            "specialty": d.specialty,
            "experience_years": d.experience_years,
            "consultation_fee": float(a.consultation_fee),
            "follow_up_fee": float(a.follow_up_fee),
            "registration_number": d.registration_number
        })
    return result

@router.get("/services")
def get_clinic_services(
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Session = Depends(get_db)
):
    services = db.query(ClinicService).filter(
        ClinicService.clinic_id == current_clinic.id,
        ClinicService.is_active == True
    ).all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "category": s.category,
            "price": float(s.price),
            "tax_rate_percent": s.tax_rate_percent
        }
        for s in services
    ]

