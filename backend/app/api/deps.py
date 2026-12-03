from typing import Optional
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from pymongo.database import Database

from app.database import get_db
from app.config import settings
from app.models.user import User, UserRole, Role
from app.models.clinic import Clinic, ClinicStaff
from app.core.permissions import ROLE_PERMISSIONS, Permission

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/login")


def get_user_roles_and_names(db: Database, user_id: str) -> tuple[list[dict], list[str]]:
    """Returns (user_role_docs, role_names) for a user."""
    user_roles = list(db[UserRole.COLLECTION_NAME].find({"user_id": user_id}))
    if not user_roles:
        return [], []
    role_ids = list({ur["role_id"] for ur in user_roles})
    roles_by_id = {
        r["id"]: r["name"]
        for r in db[Role.COLLECTION_NAME].find({"id": {"$in": role_ids}})
    }
    role_names = [roles_by_id[ur["role_id"]] for ur in user_roles if ur["role_id"] in roles_by_id]
    return user_roles, role_names


def get_current_user(
    db: Database = Depends(get_db),
    token: str = Depends(oauth2_scheme)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: Optional[str] = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user_doc = db[User.COLLECTION_NAME].find_one({"id": user_id, "is_active": True})
    user = User.from_mongo(user_doc)
    if user is None:
        raise credentials_exception
    return user


def get_current_user_roles(
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db)
) -> list[str]:
    _, role_names = get_user_roles_and_names(db, current_user.id)
    return role_names


def require_role(allowed_roles: list[str]):
    def role_checker(
        current_user: User = Depends(get_current_user),
        role_names: list[str] = Depends(get_current_user_roles)
    ):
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
        role_names: list[str] = Depends(get_current_user_roles)
    ):
        for role_name in role_names:
            if role_name == "Super Admin":
                return current_user
            allowed_perms = ROLE_PERMISSIONS.get(role_name, [])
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
    db: Database = Depends(get_db)
) -> Clinic:
    """Enforces multi-tenant isolation. Verifies that the authenticated user belongs to the requested clinic."""
    user_roles, role_names = get_user_roles_and_names(db, current_user.id)
    is_super_admin = "Super Admin" in role_names

    staff_doc = db[ClinicStaff.COLLECTION_NAME].find_one({"user_id": current_user.id})
    target_clinic_id = x_clinic_id or (staff_doc["clinic_id"] if staff_doc else None)

    if not target_clinic_id and is_super_admin:
        first_clinic = Clinic.from_mongo(db[Clinic.COLLECTION_NAME].find_one())
        if not first_clinic:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clinic not found")
        return first_clinic

    if not target_clinic_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Clinic tenant context required"
        )

    if not is_super_admin:
        has_role_access = any(ur.get("clinic_id") == target_clinic_id for ur in user_roles)
        has_staff_access = bool(staff_doc and staff_doc.get("clinic_id") == target_clinic_id)
        if not (has_role_access or has_staff_access):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to requested clinic tenant"
            )

    clinic = Clinic.from_mongo(db[Clinic.COLLECTION_NAME].find_one({"id": target_clinic_id}))
    if not clinic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clinic not found")
    return clinic
