from datetime import datetime
from typing import ClassVar, Optional
from pydantic import Field

from app.database import utc_now
from app.models.base import MongoDocument


class Notification(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "notifications"

    user_id: str
    title: str
    message: str
    notification_type: str
    reference_id: Optional[str] = None
    is_read: bool = False
    created_at: datetime = Field(default_factory=utc_now)


class SMSLog(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "sms_logs"

    clinic_id: Optional[str] = None
    recipient_phone: str
    template_name: str
    dlt_template_id: str = "DLT-ASALSEHAT-01"
    message_content: str
    provider: str = "MOCK_DLT"
    delivery_status: str = "DELIVERED"
    sent_at: datetime = Field(default_factory=utc_now)
