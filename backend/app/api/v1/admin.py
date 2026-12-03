import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.database import Database

from app.database import get_db
from app.models.clinic import Clinic, ClinicSubscription, ClinicStaff
from app.models.doctor import Doctor, DoctorClinicAssociation
from app.models.patient import PatientIdentity
from app.models.user import User, Role, UserRole
from app.core.security import get_password_hash
from app.schemas.auth import AdminUserCreate
from app.api.deps import require_role, get_user_roles_and_names

router = APIRouter(prefix="/admin", tags=["Platform Super-Admin"])

ALLOWED_ADMIN_CREATED_ROLES = {
    "Super Admin": "platform_admin",
    "Doctor": "doctor",
    "Receptionist": "clinic_staff",
    "Patient": "patient",
}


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
    from app.models.lab import Laboratory
    from app.models.appointment import Appointment
    total_labs = db[Laboratory.COLLECTION_NAME].count_documents({})
    total_appointments = db[Appointment.COLLECTION_NAME].count_documents({})

    total_mrr = sum(float(s.get("monthly_price", 0)) for s in active_subs)

    clinics = list(db[Clinic.COLLECTION_NAME].find({}))
    subs_by_clinic = {}
    for s in db[ClinicSubscription.COLLECTION_NAME].find({}):
        subs_by_clinic.setdefault(s["clinic_id"], []).append(s)

    from app.models.patient import PatientClinicProfile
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


@router.get("/users")
def list_platform_users(
    current_user: User = Depends(require_role(["Super Admin"])),
    db: Database = Depends(get_db)
):
    users = list(db[User.COLLECTION_NAME].find({}))
    result = []
    for u in users:
        user_roles, role_names = get_user_roles_and_names(db, u["id"])
        clinic_ids = [ur["clinic_id"] for ur in user_roles if ur.get("clinic_id")]
        result.append({
            "id": u["id"],
            "full_name": u["full_name"],
            "phone_number": u["phone_number"],
            "email": u.get("email"),
            "user_type": u["user_type"],
            "roles": role_names,
            "clinic_ids": clinic_ids,
            "is_active": u.get("is_active", True),
        })
    return result


@router.post("/users", status_code=status.HTTP_201_CREATED)
def create_platform_user(
    request: AdminUserCreate,
    current_user: User = Depends(require_role(["Super Admin"])),
    db: Database = Depends(get_db)
):
    if request.role not in ALLOWED_ADMIN_CREATED_ROLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role. Allowed roles: {', '.join(ALLOWED_ADMIN_CREATED_ROLES.keys())}"
        )

    clean_phone = request.phone_number.strip().replace(" ", "").replace("-", "")
    if clean_phone.startswith("+91"):
        clean_phone = clean_phone[3:]

    if db[User.COLLECTION_NAME].find_one({"phone_number": clean_phone}):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Phone number already registered")

    if request.email and db[User.COLLECTION_NAME].find_one({"email": request.email}):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    role_doc = db[Role.COLLECTION_NAME].find_one({"name": request.role})
    if not role_doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Role '{request.role}' not found")

    clinic_doc = None
    if request.role in ("Doctor", "Receptionist"):
        if not request.clinic_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"clinic_id is required when creating a {request.role}"
            )
        clinic_doc = db[Clinic.COLLECTION_NAME].find_one({"id": request.clinic_id})
        if not clinic_doc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clinic not found")

    user_type = ALLOWED_ADMIN_CREATED_ROLES[request.role]
    new_user = User(
        phone_number=clean_phone,
        email=request.email,
        hashed_password=get_password_hash(request.password),
        full_name=request.full_name,
        user_type=user_type,
        is_active=True,
        is_verified=True,
    )
    db[User.COLLECTION_NAME].insert_one(new_user.to_mongo())

    db[UserRole.COLLECTION_NAME].insert_one(
        UserRole(
            user_id=new_user.id,
            role_id=role_doc["id"],
            clinic_id=clinic_doc["id"] if clinic_doc else None,
        ).to_mongo()
    )

    extra_profile: dict = {}
    if request.role == "Receptionist" and clinic_doc:
        staff = ClinicStaff(
            user_id=new_user.id,
            clinic_id=clinic_doc["id"],
            role_title="Receptionist",
        )
        db[ClinicStaff.COLLECTION_NAME].insert_one(staff.to_mongo())
        extra_profile["clinic_staff_id"] = staff.id

    elif request.role == "Doctor" and clinic_doc:
        reg_no = request.registration_number or f"JKMC-{datetime.utcnow().year}-{uuid.uuid4().hex[:6].upper()}"
        doctor = Doctor(
            user_id=new_user.id,
            registration_number=reg_no,
            specialty=request.specialty or "General Medicine",
            is_verified=True,
        )
        db[Doctor.COLLECTION_NAME].insert_one(doctor.to_mongo())
        db[DoctorClinicAssociation.COLLECTION_NAME].insert_one(
            DoctorClinicAssociation(
                doctor_id=doctor.id,
                clinic_id=clinic_doc["id"],
                consultation_fee=request.consultation_fee,
                follow_up_fee=request.follow_up_fee,
                is_primary=True,
            ).to_mongo()
        )
        extra_profile["doctor_id"] = doctor.id
        extra_profile["registration_number"] = reg_no

    elif request.role == "Patient":
        if not db[PatientIdentity.COLLECTION_NAME].find_one({"phone_number": clean_phone}):
            count_global = db[PatientIdentity.COLLECTION_NAME].count_documents({}) + 1
            ident = PatientIdentity(
                user_id=new_user.id,
                global_patient_id=f"AS-PAT-{count_global:06d}",
                full_name=request.full_name,
                phone_number=clean_phone,
                email=request.email,
            )
            db[PatientIdentity.COLLECTION_NAME].insert_one(ident.to_mongo())
            extra_profile["patient_identity_id"] = ident.id
            extra_profile["global_patient_id"] = ident.global_patient_id

    return {
        "success": True,
        "user_id": new_user.id,
        "full_name": new_user.full_name,
        "phone_number": new_user.phone_number,
        "role": request.role,
        "user_type": new_user.user_type,
        "clinic_id": clinic_doc["id"] if clinic_doc else None,
        **extra_profile,
    }
