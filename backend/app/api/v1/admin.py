from fastapi import APIRouter, Depends
from pymongo.database import Database

from app.database import get_db
from app.models.clinic import Clinic, ClinicSubscription
from app.models.doctor import Doctor
from app.models.patient import PatientIdentity, PatientClinicProfile
from app.models.appointment import Appointment
from app.models.lab import Laboratory
from app.models.user import User
from app.api.deps import require_role

router = APIRouter(prefix="/admin", tags=["Platform Super-Admin"])


@router.get("/dashboard")
def get_superadmin_dashboard(
    current_user: User = Depends(require_role(["Super Admin"])),
    db: Database = Depends(get_db)
):
    total_clinics = db[Clinic.COLLECTION_NAME].count_documents({})
    active_subs = list(db[ClinicSubscription.COLLECTION_NAME].find({"status": "active"}))
    active_subscriptions = len(active_subs)
    total_patients = db[PatientIdentity.COLLECTION_NAME].count_documents({})
    total_doctors = db[Doctor.COLLECTION_NAME].count_documents({})
    total_labs = db[Laboratory.COLLECTION_NAME].count_documents({})
    total_appointments = db[Appointment.COLLECTION_NAME].count_documents({})

    total_mrr = sum(float(s.get("monthly_price", 0)) for s in active_subs)

    clinics = list(db[Clinic.COLLECTION_NAME].find({}))
    subs_by_clinic = {}
    for s in db[ClinicSubscription.COLLECTION_NAME].find({}):
        subs_by_clinic.setdefault(s["clinic_id"], []).append(s)

    clinic_list = []
    for c in clinics:
        c_subs = subs_by_clinic.get(c["id"], [])
        reg_patients = db[PatientClinicProfile.COLLECTION_NAME].count_documents({"clinic_id": c["id"]})
        clinic_list.append({
            "id": c["id"],
            "name": c["name"],
            "code": c["registration_code"],
            "city": c["city"],
            "phone_number": c["phone_number"],
            "is_verified": c["is_verified"],
            "is_active": c["is_active"],
            "subscription_plan": c_subs[0]["plan_tier"] if c_subs else "None",
            "registered_patients": reg_patients
        })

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
            "monthly_recurring_revenue_inr": float(total_mrr)
        },
        "subscription_tiers": [
            {"tier": "Basic", "price_inr": 1000, "description": "Single branch, up to 2 doctors, core ERP"},
            {"tier": "Growth", "price_inr": 1999, "description": "Up to 5 doctors, digital Rx, SMS alerts"},
            {"tier": "Premium", "price_inr": 3499, "description": "Unlimited doctors, multi-branch, lab integrations, priority support"}
        ],
        "clinics": clinic_list
    }
