from typing import Optional, List
from pydantic import BaseModel, EmailStr

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    refresh_token: str
    user_id: str
    user_type: str
    full_name: str
    clinic_id: Optional[str] = None
    clinic_name: Optional[str] = None
    roles: List[str] = []

class LoginRequest(BaseModel):
    phone_number: str
    password: str
    clinic_id: Optional[str] = None

class OTPLoginRequest(BaseModel):
    phone_number: str
    otp: str

class SendOTPRequest(BaseModel):
    phone_number: str

class UserCreate(BaseModel):
    phone_number: str
    password: str
    full_name: str
    email: Optional[EmailStr] = None
    user_type: str # 'patient', 'clinic_staff', 'doctor'
    clinic_id: Optional[str] = None


class AdminUserCreate(BaseModel):
    phone_number: str
    password: str
    full_name: str
    email: Optional[EmailStr] = None
    role: str  # 'Super Admin', 'Doctor', 'Receptionist', 'Patient'
    clinic_id: Optional[str] = None
    specialty: Optional[str] = "General Medicine"
    registration_number: Optional[str] = None
    consultation_fee: float = 500.0
    follow_up_fee: float = 300.0

class UserResponse(BaseModel):
    id: str
    phone_number: str
    full_name: str
    email: Optional[str] = None
    user_type: str
    is_active: bool

    class Config:
        from_attributes = True

