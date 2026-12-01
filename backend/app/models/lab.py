import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, Text, Numeric
from sqlalchemy.orm import relationship
from app.database import Base

class Laboratory(Base):
    __tablename__ = "laboratories"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False) # e.g. "Valley PathLabs & Imaging"
    code = Column(String(50), unique=True, index=True, nullable=False) # e.g. "LAB-VPL-SXR"
    address = Column(Text, nullable=False) # "Rajbagh, Srinagar, Kashmir"
    phone_number = Column(String(20), nullable=False)
    email = Column(String(255), nullable=True)
    license_number = Column(String(100), nullable=False)
    is_verified = Column(Boolean, default=True, nullable=False)
    integration_mode = Column(String(50), default="MANUAL_FALLBACK", nullable=False) # 'REST_API', 'HL7_FHIR', 'MANUAL_FALLBACK'
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    tests = relationship("LaboratoryTest", back_populates="laboratory", cascade="all, delete-orphan")
    orders = relationship("LaboratoryOrder", back_populates="laboratory")

class LaboratoryTest(Base):
    __tablename__ = "laboratory_tests"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    laboratory_id = Column(String(36), ForeignKey("laboratories.id", ondelete="CASCADE"), nullable=False)
    test_code = Column(String(50), index=True, nullable=False) # e.g. "LIPID-PROF", "HBA1C", "CBC"
    test_name = Column(String(255), nullable=False) # "Comprehensive Lipid Profile"
    category = Column(String(100), default="Pathology", nullable=False) # 'Pathology', 'Biochemistry', 'Microbiology', 'Radiology'
    sample_type = Column(String(100), default="Blood (Serum)", nullable=False)
    turnaround_hours = Column(Integer, default=24, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    laboratory = relationship("Laboratory", back_populates="tests")

class LaboratoryOrder(Base):
    __tablename__ = "laboratory_orders"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    order_number = Column(String(50), unique=True, index=True, nullable=False) # e.g. "LBO-202611-0010"
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), nullable=False)
    doctor_id = Column(String(36), ForeignKey("doctors.id", ondelete="SET NULL"), nullable=True)
    patient_identity_id = Column(String(36), ForeignKey("patient_identities.id", ondelete="CASCADE"), index=True, nullable=False)
    laboratory_id = Column(String(36), ForeignKey("laboratories.id", ondelete="CASCADE"), nullable=False)
    
    test_names = Column(Text, nullable=False) # Comma-separated or JSON list
    clinical_notes = Column(Text, nullable=True)
    status = Column(String(50), default="Ordered", index=True, nullable=False) # 'Ordered', 'Sample Collected', 'Processing', 'Report Ready', 'Cancelled'
    total_amount = Column(Numeric(10, 2), default=0.0, nullable=False)
    ordered_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    laboratory = relationship("Laboratory", back_populates="orders")
    reports = relationship("LabReport", back_populates="order", cascade="all, delete-orphan")
    clinic = relationship("Clinic")

class LabReport(Base):
    __tablename__ = "lab_reports"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    order_id = Column(String(36), ForeignKey("laboratory_orders.id", ondelete="CASCADE"), nullable=False)
    patient_identity_id = Column(String(36), ForeignKey("patient_identities.id", ondelete="CASCADE"), index=True, nullable=False)
    report_title = Column(String(255), nullable=False)
    result_summary = Column(Text, nullable=False)
    is_abnormal = Column(Boolean, default=False, nullable=False)
    document_url = Column(String(500), nullable=True)
    released_by = Column(String(150), default="Pathologist", nullable=False)
    released_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    order = relationship("LaboratoryOrder", back_populates="reports")

