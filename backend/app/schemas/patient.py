from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel, Field

class PatientRegisterRequest(BaseModel):
    phone_number: str = Field(..., description="Patient mobile number (10 digits)")
    full_name: str
    email: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = "Male"
    blood_group: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = "Srinagar"
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    file_number: Optional[str] = None # Legacy or clinic-specific physical file number
    initial_complaint: Optional[str] = None
    auto_create_appointment: bool = False
    doctor_id: Optional[str] = None

class PatientClinicProfileResponse(BaseModel):
    id: str
    clinic_id: str
    clinic_name: Optional[str] = None
    clinic_patient_id: str # e.g. "KHO-00125"
    file_number: Optional[str] = None
    outstanding_balance: int = 0
    registered_at: datetime

    class Config:
        from_attributes = True

class PatientDetailResponse(BaseModel):
    id: str # patient_identity_id
    global_patient_id: str # "AS-PAT-000101"
    full_name: str
    phone_number: str
    email: Optional[str] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    blood_group: Optional[str] = None
    address: Optional[str] = None
    city: str
    created_at: datetime
    clinic_profile: Optional[PatientClinicProfileResponse] = None
    other_clinic_profiles_count: int = 0

    class Config:
        from_attributes = True

