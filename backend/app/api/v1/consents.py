import uuid
from datetime import datetime, timedelta
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.consent import PatientConsent, ConsentRecordScope, ConsentAuditLog, RecordAccessLog
from app.models.patient import PatientIdentity, PatientClinicProfile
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
    db: Session = Depends(get_db)
):
    """
    Clinic B (requesting clinic) requests access to patient's records from Clinic A (source clinic).
    """
    patient = db.query(PatientIdentity).filter(PatientIdentity.id == request.patient_identity_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient identity not found")

    source_clinic = db.query(Clinic).filter(Clinic.id == request.source_clinic_id).first()
    if not source_clinic:
        raise HTTPException(status_code=404, detail="Source clinic not found")

    consent_token = f"CST-{uuid.uuid4().hex[:12].upper()}"

    consent = PatientConsent(
        patient_identity_id=patient.id,
        source_clinic_id=source_clinic.id,
        requesting_clinic_id=current_clinic.id,
        purpose_of_access=request.purpose_of_access,
        status="pending",
        consent_token=consent_token,
        requested_at=datetime.utcnow(),
        expires_at=datetime.utcnow() + timedelta(days=request.expires_in_days)
    )
    db.add(consent)
    db.flush()

    # Add audit log
    audit = ConsentAuditLog(
        consent_id=consent.id,
        action="REQUESTED",
        actor_type="CLINIC_STAFF",
        actor_user_id=current_user.id,
        notes=f"Requested by {current_clinic.name} for purpose: {request.purpose_of_access}"
    )
    db.add(audit)

    # In-app notification to patient user if exists
    if patient.user_id:
        notif = Notification(
            user_id=patient.user_id,
            title="Medical Records Sharing Request",
            message=f"{current_clinic.name} has requested access to your medical records from {source_clinic.name}.",
            notification_type="consent_request",
            reference_id=consent.id
        )
        db.add(notif)

    db.commit()

    return {
        "success": True,
        "consent_id": consent.id,
        "consent_token": consent_token,
        "status": "pending",
        "message": f"Consent request submitted. Notification dispatched to {patient.full_name}."
    }

@router.get("/patient/{patient_identity_id}/requests")
def get_patient_consent_requests(
    patient_identity_id: str,
    db: Session = Depends(get_db)
):
    """Lists all active and pending consent requests for a patient"""
    consents = db.query(PatientConsent).filter(
        PatientConsent.patient_identity_id == patient_identity_id
    ).order_by(PatientConsent.requested_at.desc()).all()

    results = []
    for c in consents:
        results.append({
            "id": c.id,
            "source_clinic_name": c.source_clinic.name,
            "requesting_clinic_name": c.requesting_clinic.name,
            "purpose_of_access": c.purpose_of_access,
            "status": c.status,
            "requested_at": c.requested_at.strftime("%d %b %Y, %I:%M %p"),
            "expires_at": c.expires_at.strftime("%d %b %Y") if c.expires_at else None,
            "granted_at": c.granted_at.strftime("%d %b %Y") if c.granted_at else None
        })
    return results

@router.post("/{consent_id}/approve")
def approve_consent(
    consent_id: str,
    request: ConsentApproveRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Patient approves consent request, granting scoped access to requesting clinic"""
    consent = db.query(PatientConsent).filter(PatientConsent.id == consent_id).first()
    if not consent:
        raise HTTPException(status_code=404, detail="Consent request not found")

    consent.status = "approved"
    consent.granted_at = datetime.utcnow()

    # Add scope
    scope = ConsentRecordScope(
        consent_id=consent.id,
        scope_type=request.scope_type,
        record_category="Prescription"
    )
    db.add(scope)

    # Audit log
    audit = ConsentAuditLog(
        consent_id=consent.id,
        action="APPROVED",
        actor_type="PATIENT",
        actor_user_id=current_user.id,
        notes=f"Approved with scope: {request.scope_type}"
    )
    db.add(audit)
    db.commit()

    return {
        "success": True,
        "status": "approved",
        "message": f"Access granted to {consent.requesting_clinic.name} until {consent.expires_at.strftime('%d %b %Y')}."
    }

@router.post("/{consent_id}/revoke")
def revoke_consent(
    consent_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Patient revokes an active consent immediately blocking all future access"""
    consent = db.query(PatientConsent).filter(PatientConsent.id == consent_id).first()
    if not consent:
        raise HTTPException(status_code=404, detail="Consent request not found")

    consent.status = "revoked"
    consent.revoked_at = datetime.utcnow()

    audit = ConsentAuditLog(
        consent_id=consent.id,
        action="REVOKED",
        actor_type="PATIENT",
        actor_user_id=current_user.id,
        notes="Patient revoked sharing consent. All subsequent access blocked."
    )
    db.add(audit)
    db.commit()

    return {
        "success": True,
        "status": "revoked",
        "message": f"Permission revoked. {consent.requesting_clinic.name} can no longer access these records."
    }

@router.get("/shared-records/{consent_id}")
def view_shared_records(
    consent_id: str,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Clinic B views records shared from Clinic A via approved consent.
    Verifies that consent is active, not revoked, and logs the access.
    """
    consent = db.query(PatientConsent).filter(PatientConsent.id == consent_id).first()
    if not consent:
        raise HTTPException(status_code=404, detail="Consent not found")

    if consent.requesting_clinic_id != current_clinic.id:
        raise HTTPException(status_code=403, detail="Your clinic is not the authorized recipient of this consent")

    if consent.status != "approved":
        raise HTTPException(
            status_code=403,
            detail=f"Access blocked. Consent status is '{consent.status}'. Patient authorization is required."
        )

    if consent.expires_at and consent.expires_at < datetime.utcnow():
        consent.status = "expired"
        db.commit()
        raise HTTPException(status_code=403, detail="Consent has expired. Please request renewed permission.")

    # Fetch authorized records from source clinic
    records = db.query(PatientMedicalRecord).filter(
        PatientMedicalRecord.patient_identity_id == consent.patient_identity_id,
        PatientMedicalRecord.source_clinic_id == consent.source_clinic_id
    ).order_by(PatientMedicalRecord.record_date.desc()).all()

    # Log this sensitive access in immutable RecordAccessLog
    for r in records:
        log_entry = RecordAccessLog(
            record_id=r.id,
            patient_identity_id=consent.patient_identity_id,
            accessed_by_clinic_id=current_clinic.id,
            accessed_by_user_id=current_user.id,
            consent_id=consent.id,
            access_type="VIEW"
        )
        db.add(log_entry)
    db.commit()

    return {
        "source_clinic": consent.source_clinic.name,
        "patient_name": consent.patient_identity.full_name,
        "purpose": consent.purpose_of_access,
        "granted_at": consent.granted_at.strftime("%d %b %Y"),
        "records": [
            {
                "id": r.id,
                "record_type": r.record_type,
                "summary": r.summary,
                "doctor_name": r.author_doctor_name,
                "source_clinic": consent.source_clinic.name,
                "date": r.record_date.strftime("%d %b %Y, %I:%M %p"),
                "is_cross_clinic": True
            }
            for r in records
        ]
    }

