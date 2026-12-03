from datetime import datetime, time
from typing import ClassVar, Optional
from pydantic import Field

from app.database import utc_now
from app.models.base import MongoDocument


class Doctor(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "doctors"

    user_id: str
    registration_number: str
    council_name: str = "Jammu & Kashmir Medical Council"
    specialty: str
    experience_years: int = 5
    bio: Optional[str] = None
    signature_url: Optional[str] = None
    is_verified: bool = True
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class DoctorQualification(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "doctor_qualifications"

    doctor_id: str
    degree: str
    institution: str
    year_completed: int


class DoctorClinicAssociation(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "doctor_clinic_associations"

    doctor_id: str
    clinic_id: str
    consultation_fee: float = 500.0
    follow_up_fee: float = 300.0
    follow_up_validity_days: int = 14
    is_primary: bool = False
    is_active: bool = True
    created_at: datetime = Field(default_factory=utc_now)


class DoctorSchedule(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "doctor_schedules"

    doctor_id: str
    clinic_id: str
    day_of_week: int  # 0=Monday, 6=Sunday
    start_time: time
    end_time: time
    slot_duration_minutes: int = 15
    max_patients: int = 20
    is_active: bool = True


class DoctorLeave(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "doctor_leaves"

    doctor_id: str
    start_date: datetime
    end_date: datetime
    reason: Optional[str] = None
    is_approved: bool = True
