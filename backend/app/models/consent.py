from datetime import datetime
from typing import ClassVar, Optional
from pydantic import Field

from app.database import utc_now
from app.models.base import MongoDocument


class PatientConsent(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "patient_consents"

    patient_identity_id: str
    source_clinic_id: str
    requesting_clinic_id: str
    requesting_doctor_id: Optional[str] = None

    purpose_of_access: str
    status: str = "pending"
    consent_token: str

    requested_at: datetime = Field(default_factory=utc_now)
    granted_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    revoked_at: Optional[datetime] = None


class ConsentRecordScope(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "consent_record_scopes"

    consent_id: str
    scope_type: str
    record_category: Optional[str] = None
    target_record_id: Optional[str] = None


class ConsentAuditLog(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "consent_audit_logs"

    consent_id: str
    action: str
    actor_type: str
    actor_user_id: Optional[str] = None
    ip_address: Optional[str] = None
    notes: Optional[str] = None
    timestamp: datetime = Field(default_factory=utc_now)


class RecordAccessLog(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "record_access_logs"

    record_id: str
    patient_identity_id: str
    accessed_by_clinic_id: str
    accessed_by_user_id: str
    consent_id: Optional[str] = None
    access_type: str = "VIEW"
    ip_address: Optional[str] = None
    timestamp: datetime = Field(default_factory=utc_now)
