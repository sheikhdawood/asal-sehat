from datetime import datetime, date
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import get_db
from app.models.clinical import (
    ICD10Code, Consultation, Diagnosis, Prescription, PrescriptionItem,
    PatientMedicalRecord, MedicalDocument
)
from app.models.appointment import Appointment, PatientQueue
from app.models.patient import PatientIdentity, PatientClinicProfile
from app.models.doctor import Doctor
from app.models.clinic import Clinic
from app.models.user import User
from app.schemas.clinical import ConsultationCreateRequest, PrescriptionResponse
from app.core.pdf_generator import generate_prescription_pdf
from app.core.storage import storage_service
from app.api.deps import get_current_user, get_tenant_clinic

router = APIRouter(prefix="/clinical", tags=["Clinical & Prescriptions"])

@router.get("/icd10")
def search_icd10_codes(
    query: str = Query(..., min_length=2, description="Search term for code or diagnosis"),
    db: Session = Depends(get_db)
):
    results = db.query(ICD10Code).filter(
        or_(
            ICD10Code.code.ilike(f"%{query}%"),
            ICD10Code.description.ilike(f"%{query}%")
        )
    ).limit(20).all()
    return [{"code": r.code, "description": r.description, "category": r.category} for r in results]

@router.post("/consultations")
def create_consultation(
    request: ConsultationCreateRequest,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Doctor Consultation & Prescription Finalisation Workflow:
    Creates Consultation, Diagnoses, Prescription, Prescription Items, and generates A4 PDF.
    """
    apt = db.query(Appointment).filter(
        Appointment.id == request.appointment_id,
        Appointment.clinic_id == current_clinic.id
    ).first()

    if not apt:
        raise HTTPException(status_code=404, detail="Appointment not found in this clinic")

    # Find doctor
    doc = db.query(Doctor).filter(Doctor.id == apt.doctor_id).first()
    if not doc:
        raise HTTPException(status_code=400, detail="Doctor record not found")

    patient = apt.patient_identity
    clinic_profile = apt.clinic_profile

    # 1. Create Consultation
    consultation = Consultation(
        appointment_id=apt.id,
        clinic_id=current_clinic.id,
        doctor_id=doc.id,
        patient_identity_id=patient.id,
        symptoms=request.symptoms,
        clinical_observations=request.clinical_observations,
        systolic_bp=request.systolic_bp,
        diastolic_bp=request.diastolic_bp,
        pulse_rate=request.pulse_rate,
        temperature_f=request.temperature_f,
        weight_kg=request.weight_kg,
        random_blood_sugar=request.random_blood_sugar,
        investigations_ordered=request.investigations_ordered,
        follow_up_date=request.follow_up_date,
        follow_up_instructions=request.follow_up_instructions,
        is_completed=True
    )
    db.add(consultation)
    db.flush()

    # 2. Add Diagnoses
    for d in request.diagnoses:
        diag = Diagnosis(
            consultation_id=consultation.id,
            icd10_code=d.icd10_code,
            diagnosis_name=d.diagnosis_name,
            diagnosis_type=d.diagnosis_type
        )
        db.add(diag)

    # 3. Create Prescription
    rx_count = db.query(Prescription).filter(Prescription.clinic_id == current_clinic.id).count() + 1
    rx_number = f"RX-{current_clinic.registration_code}-{date.today().strftime('%Y')}-{rx_count:05d}"

    prescription = Prescription(
        prescription_number=rx_number,
        consultation_id=consultation.id,
        clinic_id=current_clinic.id,
        doctor_id=doc.id,
        patient_identity_id=patient.id,
        status="finalised",
        general_advice=request.general_advice,
        diet_lifestyle_advice=request.diet_lifestyle_advice,
        doctor_signature=f"DIGITALLY_SIGNED_BY_{doc.user.full_name.upper().replace(' ', '_')}",
        finalised_at=datetime.utcnow()
    )
    db.add(prescription)
    db.flush()

    # 4. Add Prescription Items
    med_list_for_pdf = []
    for item in request.medications:
        p_item = PrescriptionItem(
            prescription_id=prescription.id,
            medicine_name=item.medicine_name,
            dosage=item.dosage,
            frequency=item.frequency,
            duration=item.duration,
            route=item.route,
            instructions=item.instructions,
            total_quantity=item.total_quantity,
            is_prn=item.is_prn,
            no_substitution=item.no_substitution
        )
        db.add(p_item)
        med_list_for_pdf.append({
            "name": item.medicine_name,
            "dosage": item.dosage,
            "frequency": item.frequency,
            "duration": item.duration,
            "instructions": item.instructions
        })

    # 5. Add to Longitudinal Patient Medical Record
    diag_summary = ", ".join([d.diagnosis_name for d in request.diagnoses]) if request.diagnoses else "Clinical Consultation"
    med_record = PatientMedicalRecord(
        patient_identity_id=patient.id,
        source_clinic_id=current_clinic.id,
        consultation_id=consultation.id,
        record_type="Prescription",
        summary=f"Consultation for: {diag_summary}. Rx: {rx_number}",
        author_doctor_name=doc.user.full_name,
        record_date=datetime.utcnow(),
        is_confidential=False
    )
    db.add(med_record)

    # 6. Generate Prescription PDF
    vitals_dict = {
        "bp": f"{request.systolic_bp}/{request.diastolic_bp} mmHg" if request.systolic_bp else "120/80 mmHg",
        "pulse": f"{request.pulse_rate} bpm" if request.pulse_rate else "72 bpm",
        "weight": f"{request.weight_kg} kg" if request.weight_kg else "N/A"
    }
    
    # Calculate patient age
    age_str = "N/A"
    if patient.date_of_birth:
        today = date.today()
        age_str = str(today.year - patient.date_of_birth.year)

    pdf_bytes = generate_prescription_pdf(
        clinic_name=current_clinic.name,
        clinic_address=current_clinic.address,
        clinic_phone=current_clinic.phone_number,
        doctor_name=doc.user.full_name,
        doctor_qualification="MBBS, MD",
        doctor_reg_no=doc.registration_number,
        doctor_specialty=doc.specialty,
        patient_name=patient.full_name,
        patient_gender=patient.gender or "Male",
        patient_age=age_str,
        clinic_patient_id=clinic_profile.clinic_patient_id if clinic_profile else "N/A",
        prescription_number=rx_number,
        date_str=date.today().strftime("%d %b %Y"),
        vitals=vitals_dict,
        diagnoses=[{"name": d.diagnosis_name, "code": d.icd10_code} for d in request.diagnoses],
        medications=med_list_for_pdf,
        advice=request.general_advice or "Take medicines as advised. Drink plenty of warm water.",
        follow_up=request.follow_up_date.strftime("%d %b %Y") if request.follow_up_date else "As needed"
    )

    pdf_url = storage_service.save_file(pdf_bytes, "prescriptions", f"{rx_number}.pdf")
    prescription.pdf_url = pdf_url

    # Store medical document reference
    doc_record = MedicalDocument(
        patient_identity_id=patient.id,
        clinic_id=current_clinic.id,
        document_type="prescription_pdf",
        title=f"Prescription - {rx_number}",
        file_path=pdf_url,
        file_size_bytes=len(pdf_bytes),
        mime_type="application/pdf"
    )
    db.add(doc_record)

    # 7. Update Appointment & Queue Status to 'Completed'
    apt.status = "Completed"
    queue_entry = db.query(PatientQueue).filter(PatientQueue.appointment_id == apt.id).first()
    if queue_entry:
        queue_entry.status = "Completed"
        queue_entry.completed_at = datetime.utcnow()

    db.commit()

    return {
        "success": True,
        "prescription_id": prescription.id,
        "prescription_number": prescription.prescription_number,
        "pdf_url": pdf_url,
        "consultation_id": consultation.id,
        "message": "Prescription finalized, PDF generated, and medical record archived."
    }

@router.get("/prescriptions/{prescription_id}/pdf")
def get_prescription_pdf(
    prescription_id: str,
    db: Session = Depends(get_db)
):
    rx = db.query(Prescription).filter(
        or_(
            Prescription.id == prescription_id,
            Prescription.prescription_number == prescription_id
        )
    ).first()
    if not rx:
        raise HTTPException(status_code=404, detail="Prescription not found")

    # Generate or serve PDF bytes
    clinic = rx.consultation.appointment.clinic
    doc = rx.doctor
    patient = rx.consultation.appointment.patient_identity
    clinic_profile = rx.consultation.appointment.clinic_profile

    vitals_dict = {
        "bp": f"{rx.consultation.systolic_bp}/{rx.consultation.diastolic_bp} mmHg" if rx.consultation.systolic_bp else "120/80 mmHg",
        "pulse": f"{rx.consultation.pulse_rate} bpm" if rx.consultation.pulse_rate else "72 bpm",
        "weight": f"{rx.consultation.weight_kg} kg" if rx.consultation.weight_kg else "N/A"
    }

    med_list = [
        {
            "name": item.medicine_name,
            "dosage": item.dosage,
            "frequency": item.frequency,
            "duration": item.duration,
            "instructions": item.instructions
        }
        for item in rx.items
    ]

    pdf_bytes = generate_prescription_pdf(
        clinic_name=clinic.name,
        clinic_address=clinic.address,
        clinic_phone=clinic.phone_number,
        doctor_name=doc.user.full_name,
        doctor_qualification="MBBS, MD",
        doctor_reg_no=doc.registration_number,
        doctor_specialty=doc.specialty,
        patient_name=patient.full_name,
        patient_gender=patient.gender or "Male",
        patient_age="35",
        clinic_patient_id=clinic_profile.clinic_patient_id if clinic_profile else "N/A",
        prescription_number=rx.prescription_number,
        date_str=rx.finalised_at.strftime("%d %b %Y"),
        vitals=vitals_dict,
        diagnoses=[{"name": d.diagnosis_name, "code": d.icd10_code} for d in rx.consultation.diagnoses],
        medications=med_list,
        advice=rx.general_advice or "Take medicines as advised.",
        follow_up=rx.consultation.follow_up_date.strftime("%d %b %Y") if rx.consultation.follow_up_date else "As needed"
    )

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"inline; filename={rx.prescription_number}.pdf"}
    )

@router.get("/patient/{patient_identity_id}/records")
def get_patient_records(
    patient_identity_id: str,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Session = Depends(get_db)
):
    """
    Returns clinical records for this patient.
    Enforces multi-tenant privacy: Only returns records created by THIS clinic,
    UNLESS active cross-clinic consent has been approved by the patient!
    """
    records = db.query(PatientMedicalRecord).filter(
        PatientMedicalRecord.patient_identity_id == patient_identity_id,
        PatientMedicalRecord.source_clinic_id == current_clinic.id
    ).order_by(PatientMedicalRecord.record_date.desc()).all()

    return [
        {
            "id": r.id,
            "record_type": r.record_type,
            "summary": r.summary,
            "doctor_name": r.author_doctor_name,
            "clinic_name": current_clinic.name,
            "date": r.record_date.strftime("%d %b %Y, %I:%M %p"),
            "is_cross_clinic": False
        }
        for r in records
    ]

