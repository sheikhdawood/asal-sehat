from typing import Generator, Optional
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from app.database import get_db
from app.config import settings
from app.models.user import User, UserRole, Role
from app.models.clinic import Clinic, ClinicStaff
from app.core.permissions import ROLE_PERMISSIONS, Permission

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")

def get_current_user(
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if user is None:
        raise credentials_exception
    return user

def get_current_user_roles(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> list[UserRole]:
    return db.query(UserRole).filter(UserRole.user_id == current_user.id).all()

def require_role(allowed_roles: list[str]):
    def role_checker(
        current_user: User = Depends(get_current_user),
        user_roles: list[UserRole] = Depends(get_current_user_roles)
    ):
        role_names = [ur.role.name for ur in user_roles if ur.role]
        if "Super Admin" in role_names:
            return current_user
        if not any(r in allowed_roles for r in role_names):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operation not permitted for current user role"
            )
        return current_user
    return role_checker

def require_permission(permission: Permission):
    def permission_checker(
        current_user: User = Depends(get_current_user),
        user_roles: list[UserRole] = Depends(get_current_user_roles)
    ):
        # Super admin has all permissions
        for ur in user_roles:
            if ur.role and ur.role.name == "Super Admin":
                return current_user
            if ur.role:
                allowed_perms = ROLE_PERMISSIONS.get(ur.role.name, [])
                if permission.value in allowed_perms:
                    return current_user
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Missing required permission: {permission.value}"
        )
    return permission_checker

def get_tenant_clinic(
    x_clinic_id: Optional[str] = Header(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Clinic:
    """Enforces multi-tenant isolation. Verifies that the authenticated user belongs to the requested clinic."""
    # Check if user is Super Admin
    user_roles = db.query(UserRole).filter(UserRole.user_id == current_user.id).all()
    is_super_admin = any(ur.role.name == "Super Admin" for ur in user_roles if ur.role)
    
    # If clinic ID provided via header or check staff / doctor membership
    staff_record = db.query(ClinicStaff).filter(ClinicStaff.user_id == current_user.id).first()
    
    target_clinic_id = x_clinic_id or (staff_record.clinic_id if staff_record else None)
    
    if not target_clinic_id and is_super_admin:
        first_clinic = db.query(Clinic).first()
        return first_clinic

    if not target_clinic_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Clinic tenant context required"
        )
        
    # Verify authorization
    if not is_super_admin:
        has_access = db.query(UserRole).filter(
            UserRole.user_id == current_user.id,
            UserRole.clinic_id == target_clinic_id
        ).first() is not None or (staff_record and staff_record.clinic_id == target_clinic_id)
        
        if not has_access:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to requested clinic tenant"
            )
            
    clinic = db.query(Clinic).filter(Clinic.id == target_clinic_id).first()
    if not clinic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clinic not found")
    return clinic

