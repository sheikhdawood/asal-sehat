import uuid
from datetime import datetime, date, time
from sqlalchemy import Column, String, Boolean, DateTime, Date, Time, ForeignKey, Integer, Text, Numeric
from sqlalchemy.orm import relationship
from app.database import Base

class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    appointment_number = Column(String(50), unique=True, index=True, nullable=False) # e.g. "APT-20261118-0042"
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), index=True, nullable=False)
    patient_identity_id = Column(String(36), ForeignKey("patient_identities.id", ondelete="CASCADE"), index=True, nullable=False)
    clinic_profile_id = Column(String(36), ForeignKey("patient_clinic_profiles.id", ondelete="CASCADE"), nullable=False)
    doctor_id = Column(String(36), ForeignKey("doctors.id", ondelete="CASCADE"), index=True, nullable=False)
    
    appointment_date = Column(Date, index=True, nullable=False)
    scheduled_start_time = Column(Time, nullable=False)
    scheduled_end_time = Column(Time, nullable=True)
    appointment_type = Column(String(50), default="Scheduled", nullable=False) # 'Scheduled', 'Walk-in', 'Follow-up', 'Emergency'
    
    # Status lifecycle: Scheduled -> Confirmed -> Checked In -> Waiting -> In Consultation -> Completed / Cancelled / No Show
    status = Column(String(50), default="Scheduled", index=True, nullable=False)
    cancellation_reason = Column(Text, nullable=True)
    chief_complaint = Column(Text, nullable=True)
    consultation_fee = Column(Numeric(10, 2), default=500.0, nullable=False)
    is_paid = Column(Boolean, default=False, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    clinic = relationship("Clinic", back_populates="appointments")
    patient_identity = relationship("PatientIdentity", back_populates="appointments")
    clinic_profile = relationship("PatientClinicProfile", back_populates="appointments")
    doctor = relationship("Doctor", back_populates="appointments")
    queue_entry = relationship("PatientQueue", back_populates="appointment", uselist=False, cascade="all, delete-orphan")
    consultation = relationship("Consultation", back_populates="appointment", uselist=False)
    status_history = relationship("AppointmentStatusHistory", back_populates="appointment", cascade="all, delete-orphan")
    invoices = relationship("Invoice", back_populates="appointment")

class PatientQueue(Base):
    __tablename__ = "patient_queue"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), index=True, nullable=False)
    doctor_id = Column(String(36), ForeignKey("doctors.id", ondelete="CASCADE"), index=True, nullable=False)
    appointment_id = Column(String(36), ForeignKey("appointments.id", ondelete="CASCADE"), unique=True, nullable=False)
    token_number = Column(Integer, nullable=False) # e.g. 1, 2, 3...
    queue_date = Column(Date, default=date.today, index=True, nullable=False)
    status = Column(String(50), default="Waiting", nullable=False) # 'Waiting', 'Called', 'In Consultation', 'Completed', 'Skipped'
    checked_in_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    called_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    appointment = relationship("Appointment", back_populates="queue_entry")
    clinic = relationship("Clinic")
    doctor = relationship("Doctor")

class AppointmentStatusHistory(Base):
    __tablename__ = "appointment_status_history"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    appointment_id = Column(String(36), ForeignKey("appointments.id", ondelete="CASCADE"), nullable=False)
    from_status = Column(String(50), nullable=True)
    to_status = Column(String(50), nullable=False)
    changed_by_user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    notes = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

    appointment = relationship("Appointment", back_populates="status_history")

