from datetime import datetime
from typing import ClassVar, Optional
from pydantic import Field

from app.database import utc_now
from app.models.base import MongoDocument


class AuditLog(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "audit_logs"

    clinic_id: Optional[str] = None
    user_id: Optional[str] = None
    action: str
    entity_name: str
    entity_id: str
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    details: Optional[str] = None
    timestamp: datetime = Field(default_factory=utc_now)


class SupportTicket(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "support_tickets"

    clinic_id: Optional[str] = None
    user_id: Optional[str] = None
    subject: str
    description: str
    priority: str = "Medium"
    status: str = "Open"
    created_at: datetime = Field(default_factory=utc_now)


class PlatformSetting(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "platform_settings"

    key: str
    value: str
    category: str = "general"
    updated_at: datetime = Field(default_factory=utc_now)
