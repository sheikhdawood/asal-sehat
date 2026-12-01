from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.clinic import Clinic, ClinicSubscription
from app.models.doctor import Doctor
from app.models.patient import PatientIdentity
from app.models.appointment import Appointment
from app.models.lab import Laboratory
from app.models.user import User, Role, UserRole
from app.models.audit import AuditLog, SupportTicket
from app.api.deps import require_role

router = APIRouter(prefix="/admin", tags=["Platform Super-Admin"])

@router.get("/dashboard")
def get_superadmin_dashboard(
    current_user: User = Depends(require_role(["Super Admin"])),
    db: Session = Depends(get_db)
):
    total_clinics = db.query(Clinic).count()
    active_subscriptions = db.query(ClinicSubscription).filter(ClinicSubscription.status == "active").count()
    total_patients = db.query(PatientIdentity).count()
    total_doctors = db.query(Doctor).count()
    total_labs = db.query(Laboratory).count()
    total_appointments = db.query(Appointment).count()

    total_mrr = db.query(func.coalesce(func.sum(ClinicSubscription.monthly_price), 0)).filter(
        ClinicSubscription.status == "active"
    ).scalar()

    clinics = db.query(Clinic).all()
    clinic_list = [
        {
            "id": c.id,
            "name": c.name,
            "code": c.registration_code,
            "city": c.city,
            "phone_number": c.phone_number,
            "is_verified": c.is_verified,
            "is_active": c.is_active,
            "subscription_plan": c.subscriptions[0].plan_tier if c.subscriptions else "None",
            "registered_patients": len(c.patient_profiles)
        }
        for c in clinics
    ]

    return {
        "platform_name": "ASAL SEHAT Healthcare Operating System",
        "region": "Srinagar, Jammu & Kashmir (Expanding across India)",
        "metrics": {
            "total_clinics": total_clinics,
            "active_subscriptions": active_subscriptions,
            "registered_patients": total_patients,
            "active_doctors": total_doctors,
            "registered_laboratories": total_labs,
            "total_consultations_booked": total_appointments,
            "monthly_recurring_revenue_inr": float(total_mrr or 0)
        },
        "subscription_tiers": [
            {"tier": "Basic", "price_inr": 1000, "description": "Single branch, up to 2 doctors, core ERP"},
            {"tier": "Growth", "price_inr": 1999, "description": "Up to 5 doctors, digital Rx, SMS alerts"},
            {"tier": "Premium", "price_inr": 3499, "description": "Unlimited doctors, multi-branch, lab integrations, priority support"}
        ],
        "clinics": clinic_list
    }

