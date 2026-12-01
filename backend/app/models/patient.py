import uuid
from datetime import datetime, date
from sqlalchemy import Column, String, Boolean, DateTime, Date, ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base

class PatientIdentity(Base):
    __tablename__ = "patient_identities"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), unique=True, nullable=True)
    global_patient_id = Column(String(50), unique=True, index=True, nullable=False) # e.g. "AS-PAT-000101"
    full_name = Column(String(255), nullable=False)
    phone_number = Column(String(20), unique=True, index=True, nullable=False)
    email = Column(String(255), nullable=True)
    date_of_birth = Column(Date, nullable=True)
    gender = Column(String(20), nullable=True) # 'Male', 'Female', 'Other'
    blood_group = Column(String(10), nullable=True) # 'A+', 'B+', 'O+', etc.
    address = Column(Text, nullable=True)
    city = Column(String(100), default="Srinagar", nullable=False)
    state = Column(String(100), default="Jammu & Kashmir", nullable=False)
    emergency_contact_name = Column(String(150), nullable=True)
    emergency_contact_phone = Column(String(20), nullable=True)
    communication_preferences = Column(String(50), default="sms,in_app", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="patient_identity")
    clinic_profiles = relationship("PatientClinicProfile", back_populates="patient_identity", cascade="all, delete-orphan")
    medical_records = relationship("PatientMedicalRecord", back_populates="patient_identity", cascade="all, delete-orphan")
    consents_granted = relationship("PatientConsent", back_populates="patient_identity", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="patient_identity")

class PatientClinicProfile(Base):
    __tablename__ = "patient_clinic_profiles"
    __table_args__ = (
        UniqueConstraint('clinic_id', 'clinic_patient_id', name='uq_clinic_patient_id'),
        UniqueConstraint('clinic_id', 'patient_identity_id', name='uq_clinic_patient_identity'),
    )

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), nullable=False)
    patient_identity_id = Column(String(36), ForeignKey("patient_identities.id", ondelete="CASCADE"), nullable=False)
    clinic_patient_id = Column(String(50), index=True, nullable=False) # e.g. "KHO-00125"
    file_number = Column(String(50), nullable=True) # Physical or clinic legacy file number
    outstanding_balance = Column(Integer, default=0, nullable=False) # In Rupees
    notes = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    registered_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    clinic = relationship("Clinic", back_populates="patient_profiles")
    patient_identity = relationship("PatientIdentity", back_populates="clinic_profiles")
    appointments = relationship("Appointment", back_populates="clinic_profile")

