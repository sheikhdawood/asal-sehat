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

class UserResponse(BaseModel):
    id: str
    phone_number: str
    full_name: str
    email: Optional[str] = None
    user_type: str
    is_active: bool

    class Config:
        from_attributes = True

