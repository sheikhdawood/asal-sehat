from datetime import datetime, date
from typing import ClassVar, Optional
from pydantic import Field

from app.database import utc_now
from app.models.base import MongoDocument


class ICD10Code(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "icd10_codes"

    code: str
    description: str
    category: Optional[str] = None
    is_common: bool = False


class Consultation(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "consultations"

    appointment_id: str
    clinic_id: str
    doctor_id: str
    patient_identity_id: str

    symptoms: str
    clinical_observations: Optional[str] = None
    systolic_bp: Optional[int] = None
    diastolic_bp: Optional[int] = None
    pulse_rate: Optional[int] = None
    temperature_f: Optional[float] = None
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    random_blood_sugar: Optional[int] = None

    investigations_ordered: Optional[str] = None
    follow_up_date: Optional[date] = None
    follow_up_instructions: Optional[str] = None
    is_completed: bool = True
    created_at: datetime = Field(default_factory=utc_now)


class Diagnosis(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "diagnoses"

    consultation_id: str
    icd10_code: Optional[str] = None
    diagnosis_name: str
    diagnosis_type: str = "Primary"
    notes: Optional[str] = None


class Prescription(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "prescriptions"

    prescription_number: str
    consultation_id: str
    clinic_id: str
    doctor_id: str
    patient_identity_id: str

    status: str = "finalised"
    pdf_url: Optional[str] = None
    doctor_signature: Optional[str] = None
    general_advice: Optional[str] = None
    diet_lifestyle_advice: Optional[str] = None

    finalised_at: datetime = Field(default_factory=utc_now)
    amendment_reason: Optional[str] = None
    created_at: datetime = Field(default_factory=utc_now)


class PrescriptionItem(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "prescription_items"

    prescription_id: str
    medicine_name: str
    dosage: str = "1 Tablet"
    frequency: str = "Once daily"
    duration: str = "7 Days"
    route: str = "Oral"
    instructions: str = "After food"
    total_quantity: Optional[str] = None
    is_prn: bool = False
    no_substitution: bool = False


class Allergy(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "allergies"

    patient_identity_id: str
    allergen: str
    reaction: Optional[str] = None
    severity: str = "Moderate"
    recorded_at: datetime = Field(default_factory=utc_now)


class MedicalDocument(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "medical_documents"

    patient_identity_id: str
    clinic_id: Optional[str] = None
    document_type: str
    title: str
    file_path: str
    file_size_bytes: int = 0
    mime_type: str = "application/pdf"
    created_at: datetime = Field(default_factory=utc_now)


class PatientMedicalRecord(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "patient_medical_records"

    patient_identity_id: str
    source_clinic_id: str
    consultation_id: Optional[str] = None
    record_type: str
    summary: str
    author_doctor_name: str
    record_date: datetime = Field(default_factory=utc_now)
    is_confidential: bool = False
