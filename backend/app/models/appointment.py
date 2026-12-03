from datetime import datetime, date, time
from typing import ClassVar, Optional
from pydantic import Field

from app.database import utc_now
from app.models.base import MongoDocument


class Appointment(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "appointments"

    appointment_number: str
    clinic_id: str
    patient_identity_id: str
    clinic_profile_id: str
    doctor_id: str

    appointment_date: date
    scheduled_start_time: time
    scheduled_end_time: Optional[time] = None
    appointment_type: str = "Scheduled"  # 'Scheduled', 'Walk-in', 'Follow-up', 'Emergency'

    status: str = "Scheduled"
    cancellation_reason: Optional[str] = None
    chief_complaint: Optional[str] = None
    consultation_fee: float = 500.0
    is_paid: bool = False

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class PatientQueue(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "patient_queue"

    clinic_id: str
    doctor_id: str
    appointment_id: str
    token_number: int
    queue_date: date = Field(default_factory=date.today)
    status: str = "Waiting"
    checked_in_at: datetime = Field(default_factory=utc_now)
    called_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class AppointmentStatusHistory(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "appointment_status_history"

    appointment_id: str
    from_status: Optional[str] = None
    to_status: str
    changed_by_user_id: Optional[str] = None
    notes: Optional[str] = None
    timestamp: datetime = Field(default_factory=utc_now)
