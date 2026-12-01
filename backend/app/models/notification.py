import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    notification_type = Column(String(50), nullable=False) # 'appointment', 'prescription', 'consent_request', 'billing', 'lab_report'
    reference_id = Column(String(50), nullable=True) # Linked entity ID
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class SMSLog(Base):
    __tablename__ = "sms_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="SET NULL"), nullable=True)
    recipient_phone = Column(String(20), nullable=False)
    template_name = Column(String(100), nullable=False) # 'PATIENT_WELCOME_REGISTRATION', 'APPOINTMENT_CONFIRMED', etc.
    dlt_template_id = Column(String(50), default="DLT-ASALSEHAT-01", nullable=False)
    message_content = Column(Text, nullable=False)
    provider = Column(String(50), default="MOCK_DLT", nullable=False)
    delivery_status = Column(String(50), default="DELIVERED", nullable=False) # 'QUEUED', 'DELIVERED', 'FAILED', 'RETRYING'
    sent_at = Column(DateTime, default=datetime.utcnow, nullable=False)

