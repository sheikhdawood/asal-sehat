import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, Text, Float, Numeric
from sqlalchemy.orm import relationship
from app.database import Base

class Clinic(Base):
    __tablename__ = "clinics"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    registration_code = Column(String(50), unique=True, index=True, nullable=False) # e.g. "KHO", "DMC"
    email = Column(String(255), nullable=True)
    phone_number = Column(String(20), nullable=False)
    address = Column(Text, nullable=False)
    city = Column(String(100), default="Srinagar", nullable=False)
    state = Column(String(100), default="Jammu & Kashmir", nullable=False)
    postal_code = Column(String(20), nullable=True)
    logo_url = Column(String(500), nullable=True)
    website = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    branches = relationship("ClinicBranch", back_populates="clinic", cascade="all, delete-orphan")
    staff = relationship("ClinicStaff", back_populates="clinic", cascade="all, delete-orphan")
    subscriptions = relationship("ClinicSubscription", back_populates="clinic", cascade="all, delete-orphan")
    settings = relationship("ClinicSettings", back_populates="clinic", uselist=False, cascade="all, delete-orphan")
    services = relationship("ClinicService", back_populates="clinic", cascade="all, delete-orphan")
    doctor_associations = relationship("DoctorClinicAssociation", back_populates="clinic", cascade="all, delete-orphan")
    patient_profiles = relationship("PatientClinicProfile", back_populates="clinic", cascade="all, delete-orphan")
    appointments = relationship("Appointment", back_populates="clinic", cascade="all, delete-orphan")
    invoices = relationship("Invoice", back_populates="clinic", cascade="all, delete-orphan")

class ClinicBranch(Base):
    __tablename__ = "clinic_branches"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False) # e.g. "Main Branch - Karan Nagar", "Branch 2 - Rajbagh"
    phone_number = Column(String(20), nullable=True)
    address = Column(Text, nullable=False)
    is_main = Column(Boolean, default=False, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    clinic = relationship("Clinic", back_populates="branches")

class ClinicStaff(Base):
    __tablename__ = "clinic_staff"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), nullable=False)
    role_title = Column(String(100), nullable=False) # 'Clinic Owner', 'Clinic Administrator', 'Receptionist', 'Billing Operator', 'Nurse'
    department = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="clinic_staff_profile")
    clinic = relationship("Clinic", back_populates="staff")

class ClinicSubscription(Base):
    __tablename__ = "clinic_subscriptions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), nullable=False)
    plan_tier = Column(String(50), nullable=False) # 'Basic' (1000), 'Growth' (1999), 'Premium' (3499)
    monthly_price = Column(Numeric(10, 2), nullable=False)
    status = Column(String(50), default="active", nullable=False) # 'active', 'expired', 'cancelled', 'trial'
    starts_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    renews_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    clinic = relationship("Clinic", back_populates="subscriptions")

class ClinicSettings(Base):
    __tablename__ = "clinic_settings"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), unique=True, nullable=False)
    patient_id_prefix = Column(String(20), default="KHO-", nullable=False)
    invoice_number_prefix = Column(String(20), default="INV-KHO-", nullable=False)
    current_patient_counter = Column(Integer, default=100, nullable=False)
    current_invoice_counter = Column(Integer, default=100, nullable=False)
    sms_notifications_enabled = Column(Boolean, default=True, nullable=False)
    consultation_buffer_minutes = Column(Integer, default=10, nullable=False)
    gstin = Column(String(50), nullable=True)

    clinic = relationship("Clinic", back_populates="settings")

class ClinicService(Base):
    __tablename__ = "clinic_services"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False) # e.g. "General Consultation", "ECG", "Dressing"
    category = Column(String(100), default="Consultation", nullable=False) # 'Consultation', 'Procedure', 'Diagnostic', 'Emergency'
    price = Column(Numeric(10, 2), nullable=False)
    tax_rate_percent = Column(Float, default=0.0, nullable=False) # e.g., 0% for standard clinical healthcare
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    clinic = relationship("Clinic", back_populates="services")

