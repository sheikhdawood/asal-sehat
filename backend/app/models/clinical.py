import uuid
from datetime import datetime, date
from sqlalchemy import Column, String, Boolean, DateTime, Date, ForeignKey, Integer, Text, Float
from sqlalchemy.orm import relationship
from app.database import Base

class ICD10Code(Base):
    __tablename__ = "icd10_codes"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code = Column(String(20), unique=True, index=True, nullable=False) # e.g. "I10", "E11.9"
    description = Column(String(255), index=True, nullable=False) # "Essential (primary) hypertension"
    category = Column(String(150), nullable=True) # "Circulatory System"
    is_common = Column(Boolean, default=False, nullable=False)

class Consultation(Base):
    __tablename__ = "consultations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    appointment_id = Column(String(36), ForeignKey("appointments.id", ondelete="CASCADE"), unique=True, nullable=False)
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), index=True, nullable=False)
    doctor_id = Column(String(36), ForeignKey("doctors.id", ondelete="CASCADE"), index=True, nullable=False)
    patient_identity_id = Column(String(36), ForeignKey("patient_identities.id", ondelete="CASCADE"), index=True, nullable=False)
    
    # Clinical fields
    symptoms = Column(Text, nullable=False) # Chief complaints & history
    clinical_observations = Column(Text, nullable=True) # Vitals, physical examination
    systolic_bp = Column(Integer, nullable=True) # e.g. 120
    diastolic_bp = Column(Integer, nullable=True) # e.g. 80
    pulse_rate = Column(Integer, nullable=True) # e.g. 72 bpm
    temperature_f = Column(Float, nullable=True) # e.g. 98.6
    weight_kg = Column(Float, nullable=True) # e.g. 70.5
    height_cm = Column(Float, nullable=True)
    random_blood_sugar = Column(Integer, nullable=True) # e.g. 110 mg/dL
    
    investigations_ordered = Column(Text, nullable=True) # Laboratory or radiology requests
    follow_up_date = Column(Date, nullable=True)
    follow_up_instructions = Column(Text, nullable=True)
    is_completed = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    appointment = relationship("Appointment", back_populates="consultation")
    doctor = relationship("Doctor", back_populates="consultations")
    diagnoses = relationship("Diagnosis", back_populates="consultation", cascade="all, delete-orphan")
    prescription = relationship("Prescription", back_populates="consultation", uselist=False, cascade="all, delete-orphan")
    medical_record_entry = relationship("PatientMedicalRecord", back_populates="consultation", uselist=False)

class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    consultation_id = Column(String(36), ForeignKey("consultations.id", ondelete="CASCADE"), nullable=False)
    icd10_code = Column(String(20), nullable=True)
    diagnosis_name = Column(String(255), nullable=False) # e.g. "Essential Hypertension"
    diagnosis_type = Column(String(50), default="Primary", nullable=False) # 'Primary', 'Secondary', 'Provisional'
    notes = Column(Text, nullable=True)

    consultation = relationship("Consultation", back_populates="diagnoses")

class Prescription(Base):
    __tablename__ = "prescriptions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    prescription_number = Column(String(50), unique=True, index=True, nullable=False) # e.g. "RX-KHO-2026-000101"
    consultation_id = Column(String(36), ForeignKey("consultations.id", ondelete="CASCADE"), unique=True, nullable=False)
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), index=True, nullable=False)
    doctor_id = Column(String(36), ForeignKey("doctors.id", ondelete="CASCADE"), index=True, nullable=False)
    patient_identity_id = Column(String(36), ForeignKey("patient_identities.id", ondelete="CASCADE"), index=True, nullable=False)
    
    status = Column(String(50), default="finalised", nullable=False) # 'draft', 'finalised', 'amended'
    pdf_url = Column(String(500), nullable=True)
    doctor_signature = Column(String(255), nullable=True) # Verified signature timestamp / hash
    general_advice = Column(Text, nullable=True)
    diet_lifestyle_advice = Column(Text, nullable=True)
    
    # Audit & Non-repudiation
    finalised_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    amendment_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    consultation = relationship("Consultation", back_populates="prescription")
    doctor = relationship("Doctor", back_populates="prescriptions")
    items = relationship("PrescriptionItem", back_populates="prescription", cascade="all, delete-orphan")

class PrescriptionItem(Base):
    __tablename__ = "prescription_items"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    prescription_id = Column(String(36), ForeignKey("prescriptions.id", ondelete="CASCADE"), nullable=False)
    medicine_name = Column(String(255), nullable=False) # e.g. "Metformin 500mg"
    dosage = Column(String(50), default="1 Tablet", nullable=False) # "1 Tablet", "2 Capsules"
    frequency = Column(String(100), default="Once daily", nullable=False) # "Once daily", "Twice daily", "Thrice daily", "SOS"
    duration = Column(String(50), default="7 Days", nullable=False) # "7 Days", "1 Month"
    route = Column(String(50), default="Oral", nullable=False) # "Oral", "Topical", "Inhalation", "Sublingual"
    instructions = Column(String(255), default="After food", nullable=False) # "After meals", "Before breakfast"
    total_quantity = Column(String(50), nullable=True) # "14 Tablets"
    is_prn = Column(Boolean, default=False, nullable=False) # As needed (pro re nata)
    no_substitution = Column(Boolean, default=False, nullable=False)

    prescription = relationship("Prescription", back_populates="items")

class Allergy(Base):
    __tablename__ = "allergies"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_identity_id = Column(String(36), ForeignKey("patient_identities.id", ondelete="CASCADE"), index=True, nullable=False)
    allergen = Column(String(255), nullable=False) # e.g. "Penicillin", "Sulfa drugs", "Peanuts"
    reaction = Column(String(255), nullable=True) # e.g. "Urticaria, Anaphylaxis"
    severity = Column(String(50), default="Moderate", nullable=False) # 'Mild', 'Moderate', 'Severe'
    recorded_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class MedicalDocument(Base):
    __tablename__ = "medical_documents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_identity_id = Column(String(36), ForeignKey("patient_identities.id", ondelete="CASCADE"), index=True, nullable=False)
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="SET NULL"), nullable=True)
    document_type = Column(String(50), nullable=False) # 'prescription_pdf', 'lab_report', 'radiology_scan', 'discharge_summary'
    title = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer, default=0, nullable=False)
    mime_type = Column(String(100), default="application/pdf", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

class PatientMedicalRecord(Base):
    __tablename__ = "patient_medical_records"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    patient_identity_id = Column(String(36), ForeignKey("patient_identities.id", ondelete="CASCADE"), index=True, nullable=False)
    source_clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), index=True, nullable=False)
    consultation_id = Column(String(36), ForeignKey("consultations.id", ondelete="SET NULL"), nullable=True)
    record_type = Column(String(50), nullable=False) # 'Consultation', 'Prescription', 'Lab Report', 'Radiology'
    summary = Column(Text, nullable=False)
    author_doctor_name = Column(String(255), nullable=False)
    record_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    is_confidential = Column(Boolean, default=False, nullable=False)

    patient_identity = relationship("PatientIdentity", back_populates="medical_records")
    consultation = relationship("Consultation", back_populates="medical_record_entry")
    clinic = relationship("Clinic")

