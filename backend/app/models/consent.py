import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.database import Base

class PatientConsent(Base):
    __tablename__ = "patient_consents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_identity_id = Column(String(36), ForeignKey("patient_identities.id", ondelete="CASCADE"), index=True, nullable=False)
    source_clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), index=True, nullable=False)
    requesting_clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), index=True, nullable=False)
    requesting_doctor_id = Column(String(36), ForeignKey("doctors.id", ondelete="SET NULL"), nullable=True)
    
    purpose_of_access = Column(Text, nullable=False) # e.g. "Ongoing clinical consultation and cardiac evaluation"
    status = Column(String(50), default="pending", index=True, nullable=False) # 'pending', 'approved', 'rejected', 'revoked', 'expired'
    consent_token = Column(String(255), unique=True, index=True, nullable=False)
    
    requested_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    granted_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)
    revoked_at = Column(DateTime, nullable=True)

    patient_identity = relationship("PatientIdentity", back_populates="consents_granted")
    source_clinic = relationship("Clinic", foreign_keys=[source_clinic_id])
    requesting_clinic = relationship("Clinic", foreign_keys=[requesting_clinic_id])
    requesting_doctor = relationship("Doctor", foreign_keys=[requesting_doctor_id])
    scopes = relationship("ConsentRecordScope", back_populates="consent", cascade="all, delete-orphan")
    audit_logs = relationship("ConsentAuditLog", back_populates="consent", cascade="all, delete-orphan")

class ConsentRecordScope(Base):
    __tablename__ = "consent_record_scopes"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    consent_id = Column(String(36), ForeignKey("patient_consents.id", ondelete="CASCADE"), nullable=False)
    scope_type = Column(String(50), nullable=False) # 'all_records', 'prescriptions_only', 'diagnostics_only', 'specific_record'
    record_category = Column(String(50), nullable=True) # 'Prescription', 'Lab Report', 'Radiology'
    target_record_id = Column(String(36), nullable=True)

    consent = relationship("PatientConsent", back_populates="scopes")

class ConsentAuditLog(Base):
    __tablename__ = "consent_audit_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    consent_id = Column(String(36), ForeignKey("patient_consents.id", ondelete="CASCADE"), nullable=False)
    action = Column(String(50), nullable=False) # 'REQUESTED', 'APPROVED', 'REJECTED', 'REVOKED', 'EXPIRED'
    actor_type = Column(String(50), nullable=False) # 'PATIENT', 'CLINIC_STAFF', 'DOCTOR', 'SYSTEM'
    actor_user_id = Column(String(36), nullable=True)
    ip_address = Column(String(45), nullable=True)
    notes = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

    consent = relationship("PatientConsent", back_populates="audit_logs")

class RecordAccessLog(Base):
    __tablename__ = "record_access_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    record_id = Column(String(36), nullable=False)
    patient_identity_id = Column(String(36), ForeignKey("patient_identities.id", ondelete="CASCADE"), index=True, nullable=False)
    accessed_by_clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), nullable=False)
    accessed_by_user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    consent_id = Column(String(36), ForeignKey("patient_consents.id", ondelete="SET NULL"), nullable=True)
    access_type = Column(String(50), default="VIEW", nullable=False) # 'VIEW', 'DOWNLOAD_PDF', 'EXPORT'
    ip_address = Column(String(45), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

