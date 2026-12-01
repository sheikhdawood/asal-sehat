from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel, Field

class PrescriptionItemInput(BaseModel):
    medicine_name: str
    dosage: str = "1 Tablet"
    frequency: str = "Once daily"
    duration: str = "7 Days"
    route: str = "Oral"
    instructions: str = "After food"
    total_quantity: Optional[str] = "7 Tablets"
    is_prn: bool = False
    no_substitution: bool = False

class DiagnosisInput(BaseModel):
    icd10_code: Optional[str] = None
    diagnosis_name: str
    diagnosis_type: str = "Primary" # 'Primary', 'Secondary'

class ConsultationCreateRequest(BaseModel):
    appointment_id: str
    symptoms: str
    clinical_observations: Optional[str] = None
    systolic_bp: Optional[int] = 120
    diastolic_bp: Optional[int] = 80
    pulse_rate: Optional[int] = 72
    temperature_f: Optional[float] = 98.6
    weight_kg: Optional[float] = None
    random_blood_sugar: Optional[int] = None
    investigations_ordered: Optional[str] = None
    follow_up_date: Optional[date] = None
    follow_up_instructions: Optional[str] = None
    
    diagnoses: List[DiagnosisInput] = []
    medications: List[PrescriptionItemInput] = []
    general_advice: Optional[str] = None
    diet_lifestyle_advice: Optional[str] = None

class PrescriptionResponse(BaseModel):
    id: str
    prescription_number: str
    status: str
    patient_name: str
    doctor_name: str
    clinic_name: str
    pdf_url: Optional[str] = None
    finalised_at: datetime
    medications_count: int

    class Config:
        from_attributes = True

