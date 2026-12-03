import re
from datetime import datetime, date, timedelta
from fastapi import APIRouter, Depends, Query
from pymongo import DESCENDING
from pymongo.database import Database

from app.database import get_db
from app.models.clinic import Clinic, ClinicService
from app.models.doctor import Doctor, DoctorClinicAssociation
from app.models.patient import PatientClinicProfile
from app.models.appointment import Appointment
from app.models.billing import Invoice, Payment
from app.models.clinical import Prescription
from app.models.user import User
from app.api.deps import get_tenant_clinic

router = APIRouter(prefix="/clinics", tags=["Clinics"])


@router.get("/")
def list_clinics(
    city: str = Query("Srinagar", description="Filter by city"),
    db: Database = Depends(get_db)
):
    clinics = list(db[Clinic.COLLECTION_NAME].find({
        "is_active": True,
        "city": {"$regex": re.escape(city), "$options": "i"}
    }))
    return [
        {
            "id": c["id"],
            "name": c["name"],
            "code": c["registration_code"],
            "address": c["address"],
            "city": c["city"],
            "phone_number": c["phone_number"],
            "logo_url": c.get("logo_url")
        }
        for c in clinics
    ]


@router.get("/dashboard")
def get_clinic_dashboard(
    time_range: str = Query("today", description="'today', 'week', 'month'"),
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Database = Depends(get_db)
):
    today = date.today()
    today_str = today.isoformat()
    today_start = datetime.combine(today, datetime.min.time())
    tomorrow_start = today_start + timedelta(days=1)

    total_registered_patients = db[PatientClinicProfile.COLLECTION_NAME].count_documents({
        "clinic_id": current_clinic.id
    })

    appt_base = {"clinic_id": current_clinic.id, "appointment_date": today_str}
    today_total = db[Appointment.COLLECTION_NAME].count_documents(appt_base)
    walk_ins = db[Appointment.COLLECTION_NAME].count_documents({**appt_base, "appointment_type": "Walk-in"})
    completed = db[Appointment.COLLECTION_NAME].count_documents({**appt_base, "status": "Completed"})
    in_consultation = db[Appointment.COLLECTION_NAME].count_documents({**appt_base, "status": "In Consultation"})
    waiting = db[Appointment.COLLECTION_NAME].count_documents({
        **appt_base,
        "status": {"$in": ["Waiting", "Checked In"]}
    })
    cancelled = db[Appointment.COLLECTION_NAME].count_documents({**appt_base, "status": "Cancelled"})

    active_doctors_count = db[DoctorClinicAssociation.COLLECTION_NAME].count_documents({
        "clinic_id": current_clinic.id,
        "is_active": True
    })

    clinic_invoice_ids = [
        inv["id"]
        for inv in db[Invoice.COLLECTION_NAME].find({"clinic_id": current_clinic.id}, {"id": 1})
    ]
    today_payments = 0.0
    if clinic_invoice_ids:
        for p in db[Payment.COLLECTION_NAME].find({
            "invoice_id": {"$in": clinic_invoice_ids},
            "payment_date": {"$gte": today_start, "$lt": tomorrow_start}
        }):
            today_payments += float(p.get("amount", 0))

    pending_balance = sum(
        float(inv.get("balance_amount", 0))
        for inv in db[Invoice.COLLECTION_NAME].find({
            "clinic_id": current_clinic.id,
            "payment_status": {"$in": ["Unpaid", "Partially Paid"]}
        })
    )

    recent_rx = list(
        db[Prescription.COLLECTION_NAME]
        .find({"clinic_id": current_clinic.id})
        .sort([("finalised_at", DESCENDING)])
        .limit(5)
    )

    doctor_ids = list({rx["doctor_id"] for rx in recent_rx if rx.get("doctor_id")})
    doctors_by_id = {
        d["id"]: d
        for d in db[Doctor.COLLECTION_NAME].find({"id": {"$in": doctor_ids}})
    } if doctor_ids else {}
    user_ids = list({d["user_id"] for d in doctors_by_id.values() if d.get("user_id")})
    users_by_id = {
        u["id"]: u
        for u in db[User.COLLECTION_NAME].find({"id": {"$in": user_ids}})
    } if user_ids else {}

    recent_activity = []
    for rx in recent_rx:
        doc = doctors_by_id.get(rx.get("doctor_id"))
        doc_user = users_by_id.get(doc["user_id"]) if doc else None
        finalised_at = rx.get("finalised_at") or datetime.utcnow()
        recent_activity.append({
            "id": f"act-{rx['id'][:6]}",
            "type": "prescription",
            "title": f"Rx {rx['prescription_number']} finalised",
            "detail": f"By {doc_user['full_name'] if doc_user else 'Doctor'}",
            "time": finalised_at.strftime("%I:%M %p"),
            "badge": "Success"
        })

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
            "today_collections": float(today_payments),
            "pending_payments": float(pending_balance)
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
    db: Database = Depends(get_db)
):
    assocs = list(db[DoctorClinicAssociation.COLLECTION_NAME].find({
        "clinic_id": current_clinic.id,
        "is_active": True
    }))
    doctor_ids = [a["doctor_id"] for a in assocs]
    doctors_by_id = {
        d["id"]: d
        for d in db[Doctor.COLLECTION_NAME].find({"id": {"$in": doctor_ids}})
    } if doctor_ids else {}
    user_ids = [d["user_id"] for d in doctors_by_id.values()]
    users_by_id = {
        u["id"]: u
        for u in db[User.COLLECTION_NAME].find({"id": {"$in": user_ids}})
    } if user_ids else {}

    result = []
    for a in assocs:
        d = doctors_by_id.get(a["doctor_id"])
        if not d:
            continue
        u = users_by_id.get(d["user_id"])
        result.append({
            "id": d["id"],
            "user_id": d["user_id"],
            "full_name": u["full_name"] if u else "Doctor",
            "specialty": d["specialty"],
            "experience_years": d["experience_years"],
            "consultation_fee": float(a["consultation_fee"]),
            "follow_up_fee": float(a["follow_up_fee"]),
            "registration_number": d["registration_number"]
        })
    return result


@router.get("/services")
def get_clinic_services(
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Database = Depends(get_db)
):
    services = list(db[ClinicService.COLLECTION_NAME].find({
        "clinic_id": current_clinic.id,
        "is_active": True
    }))
    return [
        {
            "id": s["id"],
            "name": s["name"],
            "category": s["category"],
            "price": float(s["price"]),
            "tax_rate_percent": s["tax_rate_percent"]
        }
        for s in services
    ]
