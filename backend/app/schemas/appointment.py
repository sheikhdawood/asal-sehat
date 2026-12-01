from typing import Optional
from datetime import date, time, datetime
from pydantic import BaseModel, Field

class AppointmentCreateRequest(BaseModel):
    patient_identity_id: str
    doctor_id: str
    appointment_date: date
    scheduled_start_time: str # "10:00"
    appointment_type: str = "Scheduled" # 'Scheduled', 'Walk-in', 'Follow-up', 'Emergency'
    chief_complaint: Optional[str] = None
    consultation_fee: float = 500.0

class AppointmentStatusUpdateRequest(BaseModel):
    status: str # 'Confirmed', 'Checked In', 'Waiting', 'In Consultation', 'Completed', 'Cancelled', 'No Show'
    notes: Optional[str] = None

class QueueItemResponse(BaseModel):
    id: str
    token_number: int
    queue_date: date
    status: str
    checked_in_at: datetime
    patient_name: str
    clinic_patient_id: str
    doctor_name: str
    appointment_id: str
    appointment_type: str

class AppointmentResponse(BaseModel):
    id: str
    appointment_number: str
    appointment_date: date
    scheduled_start_time: time
    scheduled_end_time: Optional[time] = None
    appointment_type: str
    status: str
    chief_complaint: Optional[str] = None
    consultation_fee: float
    is_paid: bool
    patient_name: str
    clinic_patient_id: str
    doctor_name: str
    doctor_specialty: str
    created_at: datetime

    class Config:
        from_attributes = True

