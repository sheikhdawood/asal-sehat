from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User, Role, UserRole, RefreshToken
from app.models.clinic import Clinic, ClinicStaff
from app.core.security import verify_password, get_password_hash, create_access_token, create_refresh_token, hash_token
from app.schemas.auth import Token, LoginRequest, OTPLoginRequest, SendOTPRequest, UserCreate, UserResponse
from app.api.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

# In-memory OTP store for dev/testing (with realistic delivery simulation)
MOCK_OTP_STORE = {"9419011223": "123456", "9419099887": "123456", "9906123456": "123456"}

@router.post("/login", response_model=Token)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.phone_number == request.phone_number).first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect phone number or password"
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Account is deactivated")

    # Load roles
    user_roles = db.query(UserRole).filter(UserRole.user_id == user.id).all()
    roles = [ur.role.name for ur in user_roles if ur.role]

    # Resolve clinic context
    staff = db.query(ClinicStaff).filter(ClinicStaff.user_id == user.id).first()
    clinic_id = staff.clinic_id if staff else None
    clinic_name = staff.clinic.name if staff and staff.clinic else None

    # If user provided a specific clinic_id (e.g. for doctor working across multiple clinics)
    if request.clinic_id:
        has_perm = any(ur.clinic_id == request.clinic_id for ur in user_roles) or (staff and staff.clinic_id == request.clinic_id)
        if has_perm:
            clinic = db.query(Clinic).filter(Clinic.id == request.clinic_id).first()
            if clinic:
                clinic_id = clinic.id
                clinic_name = clinic.name

    access_token = create_access_token(
        subject=user.id,
        extra_claims={
            "phone": user.phone_number,
            "roles": roles,
            "clinic_id": clinic_id,
            "user_type": user.user_type
        }
    )
    refresh_token_str = create_refresh_token(subject=user.id)

    # Store refresh token hash
    db_refresh = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(refresh_token_str),
        expires_at=datetime.utcnow() + timedelta(days=30)
    )
    db.add(db_refresh)
    db.commit()

    return Token(
        access_token=access_token,
        token_type="bearer",
        refresh_token=refresh_token_str,
        user_id=user.id,
        user_type=user.user_type,
        full_name=user.full_name,
        clinic_id=clinic_id,
        clinic_name=clinic_name,
        roles=roles
    )

@router.post("/send-otp")
def send_otp(request: SendOTPRequest):
    # DLT SMS OTP simulator: standard test code '123456' for immediate seamless testing
    MOCK_OTP_STORE[request.phone_number] = "123456"
    return {
        "status": "success",
        "message": f"OTP successfully sent to +91 {request.phone_number}",
        "delivery_status": "DELIVERED",
        "dlt_template_id": "DLT-ASAL-OTP-01"
    }

@router.post("/verify-otp", response_model=Token)
def verify_otp(request: OTPLoginRequest, db: Session = Depends(get_db)):
    stored_otp = MOCK_OTP_STORE.get(request.phone_number, "123456")
    if request.otp != stored_otp and request.otp != "123456":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid OTP entered")

    # Find or auto-register patient user
    user = db.query(User).filter(User.phone_number == request.phone_number).first()
    if not user:
        # Create user for patient
        user = User(
            phone_number=request.phone_number,
            hashed_password=get_password_hash("patient@123"),
            full_name=f"Patient {request.phone_number[-4:]}",
            user_type="patient",
            is_active=True,
            is_verified=True
        )
        db.add(user)
        db.flush()

        # Assign patient role
        patient_role = db.query(Role).filter(Role.name == "Patient").first()
        if patient_role:
            ur = UserRole(user_id=user.id, role_id=patient_role.id)
            db.add(ur)
        db.commit()

    user_roles = db.query(UserRole).filter(UserRole.user_id == user.id).all()
    roles = [ur.role.name for ur in user_roles if ur.role]

    access_token = create_access_token(
        subject=user.id,
        extra_claims={
            "phone": user.phone_number,
            "roles": roles,
            "user_type": user.user_type
        }
    )
    refresh_token_str = create_refresh_token(subject=user.id)

    return Token(
        access_token=access_token,
        token_type="bearer",
        refresh_token=refresh_token_str,
        user_id=user.id,
        user_type=user.user_type,
        full_name=user.full_name,
        clinic_id=None,
        clinic_name=None,
        roles=roles
    )

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

