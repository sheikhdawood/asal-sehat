from datetime import datetime
from typing import ClassVar, Optional
from pydantic import Field

from app.database import utc_now
from app.models.base import MongoDocument


class User(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "users"

    email: Optional[str] = None
    phone_number: str
    hashed_password: str
    full_name: str
    is_active: bool = True
    is_verified: bool = False
    user_type: str  # 'platform_admin', 'clinic_staff', 'doctor', 'patient', 'lab_staff'
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    def to_mongo(self, exclude_none: bool = False):
        data = super().to_mongo(exclude_none=exclude_none)
        # Omit null email so MongoDB sparse unique index on email permits multiple phone-only users
        if data.get("email") is None:
            data.pop("email", None)
        return data


class Role(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "roles"

    name: str
    display_name: str
    description: Optional[str] = None
    scope: str = "clinic"  # 'platform', 'clinic', 'patient', 'lab'
    permissions: str = ""  # Comma-separated permission keys


class UserRole(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "user_roles"

    user_id: str
    role_id: str
    clinic_id: Optional[str] = None
    created_at: datetime = Field(default_factory=utc_now)


class UserSession(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "user_sessions"

    user_id: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    is_active: bool = True
    expires_at: datetime
    created_at: datetime = Field(default_factory=utc_now)


class RefreshToken(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "refresh_tokens"

    user_id: str
    token_hash: str
    revoked: bool = False
    expires_at: datetime
    created_at: datetime = Field(default_factory=utc_now)
