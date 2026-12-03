from datetime import datetime, date
from typing import ClassVar, Optional
from pydantic import Field

from app.database import utc_now
from app.models.base import MongoDocument


class PatientIdentity(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "patient_identities"

    user_id: Optional[str] = None
    global_patient_id: str  # e.g. "AS-PAT-000101"
    full_name: str
    phone_number: str
    email: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    blood_group: Optional[str] = None
    address: Optional[str] = None
    city: str = "Srinagar"
    state: str = "Jammu & Kashmir"
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    communication_preferences: str = "sms,in_app"
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class PatientClinicProfile(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "patient_clinic_profiles"

    clinic_id: str
    patient_identity_id: str
    clinic_patient_id: str  # e.g. "KHO-00125"
    file_number: Optional[str] = None
    outstanding_balance: int = 0
    notes: Optional[str] = None
    is_active: bool = True
    registered_at: datetime = Field(default_factory=utc_now)
