import uuid
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException
from pymongo import DESCENDING
from pymongo.database import Database

from app.database import get_db, utc_now
from app.models.consent import PatientConsent, ConsentRecordScope, ConsentAuditLog, RecordAccessLog
from app.models.patient import PatientIdentity
from app.models.clinical import PatientMedicalRecord
from app.models.clinic import Clinic
from app.models.user import User
from app.models.notification import Notification
from app.schemas.consent import ConsentRequestCreate, ConsentApproveRequest
from app.api.deps import get_current_user, get_tenant_clinic

router = APIRouter(prefix="/consents", tags=["Patient Consent & Cross-Clinic Sharing"])


@router.post("/requests")
def create_consent_request(
    request: ConsentRequestCreate,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    patient = db[PatientIdentity.COLLECTION_NAME].find_one({"id": request.patient_identity_id})
    if not patient:
        raise HTTPException(status_code=404, detail="Patient identity not found")

    source_clinic = db[Clinic.COLLECTION_NAME].find_one({"id": request.source_clinic_id})
    if not source_clinic:
        raise HTTPException(status_code=404, detail="Source clinic not found")

    consent_token = f"CST-{uuid.uuid4().hex[:12].upper()}"
    now = utc_now()

    consent = PatientConsent(
        patient_identity_id=patient["id"],
        source_clinic_id=source_clinic["id"],
        requesting_clinic_id=current_clinic.id,
        purpose_of_access=request.purpose_of_access,
        status="pending",
        consent_token=consent_token,
        requested_at=now,
        expires_at=now + timedelta(days=request.expires_in_days)
    )
    db[PatientConsent.COLLECTION_NAME].insert_one(consent.to_mongo())

    audit = ConsentAuditLog(
        consent_id=consent.id,
        action="REQUESTED",
        actor_type="CLINIC_STAFF",
        actor_user_id=current_user.id,
        notes=f"Requested by {current_clinic.name} for purpose: {request.purpose_of_access}"
    )
    db[ConsentAuditLog.COLLECTION_NAME].insert_one(audit.to_mongo())

    if patient.get("user_id"):
        notif = Notification(
            user_id=patient["user_id"],
            title="Medical Records Sharing Request",
            message=f"{current_clinic.name} has requested access to your medical records from {source_clinic['name']}.",
            notification_type="consent_request",
            reference_id=consent.id
        )
        db[Notification.COLLECTION_NAME].insert_one(notif.to_mongo())

    return {
        "success": True,
        "consent_id": consent.id,
        "consent_token": consent_token,
        "status": "pending",
        "message": f"Consent request submitted. Notification dispatched to {patient['full_name']}."
    }


@router.get("/patient/{patient_identity_id}/requests")
def get_patient_consent_requests(
    patient_identity_id: str,
    db: Database = Depends(get_db)
):
    consents = list(
        db[PatientConsent.COLLECTION_NAME]
        .find({"patient_identity_id": patient_identity_id})
        .sort([("requested_at", DESCENDING)])
    )

    clinic_ids = list({
        cid
        for c in consents
        for cid in (c["source_clinic_id"], c["requesting_clinic_id"])
    })
    clinics_by_id = {c["id"]: c["name"] for c in db[Clinic.COLLECTION_NAME].find({"id": {"$in": clinic_ids}})} if clinic_ids else {}

    return [
        {
            "id": c["id"],
            "source_clinic_name": clinics_by_id.get(c["source_clinic_id"], "Clinic"),
            "requesting_clinic_name": clinics_by_id.get(c["requesting_clinic_id"], "Clinic"),
            "purpose_of_access": c["purpose_of_access"],
            "status": c["status"],
            "requested_at": c["requested_at"].strftime("%d %b %Y, %I:%M %p"),
            "expires_at": c["expires_at"].strftime("%d %b %Y") if c.get("expires_at") else None,
            "granted_at": c["granted_at"].strftime("%d %b %Y") if c.get("granted_at") else None
        }
        for c in consents
    ]


@router.post("/{consent_id}/approve")
def approve_consent(
    consent_id: str,
    request: ConsentApproveRequest,
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    consent = db[PatientConsent.COLLECTION_NAME].find_one({"id": consent_id})
    if not consent:
        raise HTTPException(status_code=404, detail="Consent request not found")

    now = utc_now()
    db[PatientConsent.COLLECTION_NAME].update_one(
        {"id": consent["id"]},
        {"$set": {"status": "approved", "granted_at": now}}
    )

    scope = ConsentRecordScope(
        consent_id=consent["id"],
        scope_type=request.scope_type,
        record_category="Prescription"
    )
    db[ConsentRecordScope.COLLECTION_NAME].insert_one(scope.to_mongo())

    audit = ConsentAuditLog(
        consent_id=consent["id"],
        action="APPROVED",
        actor_type="PATIENT",
        actor_user_id=current_user.id,
        notes=f"Approved with scope: {request.scope_type}"
    )
    db[ConsentAuditLog.COLLECTION_NAME].insert_one(audit.to_mongo())

    req_clinic = db[Clinic.COLLECTION_NAME].find_one({"id": consent["requesting_clinic_id"]})
    req_clinic_name = req_clinic["name"] if req_clinic else "Clinic"
    exp_str = consent["expires_at"].strftime("%d %b %Y") if consent.get("expires_at") else ""

    return {
        "success": True,
        "status": "approved",
        "message": f"Access granted to {req_clinic_name} until {exp_str}."
    }


@router.post("/{consent_id}/revoke")
def revoke_consent(
    consent_id: str,
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    consent = db[PatientConsent.COLLECTION_NAME].find_one({"id": consent_id})
    if not consent:
        raise HTTPException(status_code=404, detail="Consent request not found")

    db[PatientConsent.COLLECTION_NAME].update_one(
        {"id": consent["id"]},
        {"$set": {"status": "revoked", "revoked_at": utc_now()}}
    )

    audit = ConsentAuditLog(
        consent_id=consent["id"],
        action="REVOKED",
        actor_type="PATIENT",
        actor_user_id=current_user.id,
        notes="Patient revoked sharing consent. All subsequent access blocked."
    )
    db[ConsentAuditLog.COLLECTION_NAME].insert_one(audit.to_mongo())

    req_clinic = db[Clinic.COLLECTION_NAME].find_one({"id": consent["requesting_clinic_id"]})
    req_clinic_name = req_clinic["name"] if req_clinic else "Clinic"

    return {
        "success": True,
        "status": "revoked",
        "message": f"Permission revoked. {req_clinic_name} can no longer access these records."
    }


@router.get("/shared-records/{consent_id}")
def view_shared_records(
    consent_id: str,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    consent = db[PatientConsent.COLLECTION_NAME].find_one({"id": consent_id})
    if not consent:
        raise HTTPException(status_code=404, detail="Consent not found")

    if consent["requesting_clinic_id"] != current_clinic.id:
        raise HTTPException(status_code=403, detail="Your clinic is not the authorized recipient of this consent")

    if consent["status"] != "approved":
        raise HTTPException(
            status_code=403,
            detail=f"Access blocked. Consent status is '{consent['status']}'. Patient authorization is required."
        )

    if consent.get("expires_at") and consent["expires_at"] < utc_now():
        db[PatientConsent.COLLECTION_NAME].update_one(
            {"id": consent["id"]},
            {"$set": {"status": "expired"}}
        )
        raise HTTPException(status_code=403, detail="Consent has expired. Please request renewed permission.")

    records = list(
        db[PatientMedicalRecord.COLLECTION_NAME]
        .find({
            "patient_identity_id": consent["patient_identity_id"],
            "source_clinic_id": consent["source_clinic_id"]
        })
        .sort([("record_date", DESCENDING)])
    )

    if records:
        db[RecordAccessLog.COLLECTION_NAME].insert_many([
            RecordAccessLog(
                record_id=r["id"],
                patient_identity_id=consent["patient_identity_id"],
                accessed_by_clinic_id=current_clinic.id,
                accessed_by_user_id=current_user.id,
                consent_id=consent["id"],
                access_type="VIEW"
            ).to_mongo()
            for r in records
        ])

    source_clinic = db[Clinic.COLLECTION_NAME].find_one({"id": consent["source_clinic_id"]})
    source_clinic_name = source_clinic["name"] if source_clinic else "Clinic"
    patient = db[PatientIdentity.COLLECTION_NAME].find_one({"id": consent["patient_identity_id"]})

    return {
        "source_clinic": source_clinic_name,
        "patient_name": patient["full_name"] if patient else "Patient",
        "purpose": consent["purpose_of_access"],
        "granted_at": consent["granted_at"].strftime("%d %b %Y"),
        "records": [
            {
                "id": r["id"],
                "record_type": r["record_type"],
                "summary": r["summary"],
                "doctor_name": r["author_doctor_name"],
                "source_clinic": source_clinic_name,
                "date": r["record_date"].strftime("%d %b %Y, %I:%M %p"),
                "is_cross_clinic": True
            }
            for r in records
        ]
    }
