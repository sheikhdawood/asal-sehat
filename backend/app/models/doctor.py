import uuid
from datetime import datetime, time
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, Text, Time, Numeric
from sqlalchemy.orm import relationship
from app.database import Base

class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    registration_number = Column(String(100), unique=True, nullable=False) # State Medical Council Reg No.
    council_name = Column(String(150), default="Jammu & Kashmir Medical Council", nullable=False)
    specialty = Column(String(150), nullable=False) # e.g. "Cardiology", "General Medicine", "Pediatrics"
    experience_years = Column(Integer, default=5, nullable=False)
    bio = Column(Text, nullable=True)
    signature_url = Column(String(500), nullable=True)
    is_verified = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="doctor_profile")
    qualifications = relationship("DoctorQualification", back_populates="doctor", cascade="all, delete-orphan")
    clinic_associations = relationship("DoctorClinicAssociation", back_populates="doctor", cascade="all, delete-orphan")
    schedules = relationship("DoctorSchedule", back_populates="doctor", cascade="all, delete-orphan")
    leaves = relationship("DoctorLeave", back_populates="doctor", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="doctor")
    consultations = relationship("Consultation", back_populates="doctor")
    prescriptions = relationship("Prescription", back_populates="doctor")

class DoctorQualification(Base):
    __tablename__ = "doctor_qualifications"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    doctor_id = Column(String(36), ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False)
    degree = Column(String(100), nullable=False) # e.g. "MBBS", "MD", "DM Cardiology"
    institution = Column(String(255), nullable=False) # e.g. "Government Medical College, Srinagar"
    year_completed = Column(Integer, nullable=False)

    doctor = relationship("Doctor", back_populates="qualifications")

class DoctorClinicAssociation(Base):
    __tablename__ = "doctor_clinic_associations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    doctor_id = Column(String(36), ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False)
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), nullable=False)
    consultation_fee = Column(Numeric(10, 2), default=500.0, nullable=False)
    follow_up_fee = Column(Numeric(10, 2), default=300.0, nullable=False)
    follow_up_validity_days = Column(Integer, default=14, nullable=False)
    is_primary = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    doctor = relationship("Doctor", back_populates="clinic_associations")
    clinic = relationship("Clinic", back_populates="doctor_associations")

class DoctorSchedule(Base):
    __tablename__ = "doctor_schedules"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    doctor_id = Column(String(36), ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False)
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), nullable=False)
    day_of_week = Column(Integer, nullable=False) # 0=Monday, 6=Sunday
    start_time = Column(Time, nullable=False) # e.g. 09:00:00
    end_time = Column(Time, nullable=False) # e.g. 13:00:00
    slot_duration_minutes = Column(Integer, default=15, nullable=False)
    max_patients = Column(Integer, default=20, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    doctor = relationship("Doctor", back_populates="schedules")
    clinic = relationship("Clinic")

class DoctorLeave(Base):
    __tablename__ = "doctor_leaves"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    doctor_id = Column(String(36), ForeignKey("doctors.id", ondelete="CASCADE"), nullable=False)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    reason = Column(Text, nullable=True)
    is_approved = Column(Boolean, default=True, nullable=False)

    doctor = relationship("Doctor", back_populates="leaves")

