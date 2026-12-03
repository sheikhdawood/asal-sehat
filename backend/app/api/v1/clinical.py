import re
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pymongo import DESCENDING
from pymongo.database import Database

from app.database import get_db, utc_now, from_date_str
from app.models.clinical import (
    ICD10Code, Consultation, Diagnosis, Prescription, PrescriptionItem,
    PatientMedicalRecord, MedicalDocument
)
from app.models.appointment import Appointment, PatientQueue
from app.models.patient import PatientIdentity, PatientClinicProfile
from app.models.doctor import Doctor
from app.models.clinic import Clinic
from app.models.user import User
from app.schemas.clinical import ConsultationCreateRequest
from app.core.pdf_generator import generate_prescription_pdf
from app.core.storage import storage_service
from app.api.deps import get_current_user, get_tenant_clinic

router = APIRouter(prefix="/clinical", tags=["Clinical & Prescriptions"])


@router.get("/icd10")
def search_icd10_codes(
    query: str = Query(..., min_length=2, description="Search term for code or diagnosis"),
    db: Database = Depends(get_db)
):
    regex = {"$regex": re.escape(query), "$options": "i"}
    results = list(
        db[ICD10Code.COLLECTION_NAME]
        .find({"$or": [{"code": regex}, {"description": regex}]})
        .limit(20)
    )
    return [{"code": r["code"], "description": r["description"], "category": r.get("category")} for r in results]


@router.post("/consultations")
def create_consultation(
    request: ConsultationCreateRequest,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    apt = db[Appointment.COLLECTION_NAME].find_one({
        "id": request.appointment_id,
        "clinic_id": current_clinic.id
    })
    if not apt:
        raise HTTPException(status_code=404, detail="Appointment not found in this clinic")

    doc = db[Doctor.COLLECTION_NAME].find_one({"id": apt["doctor_id"]})
    if not doc:
        raise HTTPException(status_code=400, detail="Doctor record not found")

    doc_user = db[User.COLLECTION_NAME].find_one({"id": doc["user_id"]})
    doc_name = doc_user["full_name"] if doc_user else "Doctor"

    patient = db[PatientIdentity.COLLECTION_NAME].find_one({"id": apt["patient_identity_id"]})
    clinic_profile = db[PatientClinicProfile.COLLECTION_NAME].find_one({"id": apt["clinic_profile_id"]})

    consultation = Consultation(
        appointment_id=apt["id"],
        clinic_id=current_clinic.id,
        doctor_id=doc["id"],
        patient_identity_id=patient["id"],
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
    db[Consultation.COLLECTION_NAME].insert_one(consultation.to_mongo())

    if request.diagnoses:
        db[Diagnosis.COLLECTION_NAME].insert_many([
            Diagnosis(
                consultation_id=consultation.id,
                icd10_code=d.icd10_code,
                diagnosis_name=d.diagnosis_name,
                diagnosis_type=d.diagnosis_type
            ).to_mongo()
            for d in request.diagnoses
        ])

    rx_count = db[Prescription.COLLECTION_NAME].count_documents({"clinic_id": current_clinic.id}) + 1
    rx_number = f"RX-{current_clinic.registration_code}-{date.today().strftime('%Y')}-{rx_count:05d}"

    prescription = Prescription(
        prescription_number=rx_number,
        consultation_id=consultation.id,
        clinic_id=current_clinic.id,
        doctor_id=doc["id"],
        patient_identity_id=patient["id"],
        status="finalised",
        general_advice=request.general_advice,
        diet_lifestyle_advice=request.diet_lifestyle_advice,
        doctor_signature=f"DIGITALLY_SIGNED_BY_{doc_name.upper().replace(' ', '_')}",
        finalised_at=utc_now()
    )

    med_list_for_pdf = []
    rx_item_docs = []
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
        rx_item_docs.append(p_item.to_mongo())
        med_list_for_pdf.append({
            "name": item.medicine_name,
            "dosage": item.dosage,
            "frequency": item.frequency,
            "duration": item.duration,
            "instructions": item.instructions
        })

    if rx_item_docs:
        db[PrescriptionItem.COLLECTION_NAME].insert_many(rx_item_docs)

    diag_summary = ", ".join([d.diagnosis_name for d in request.diagnoses]) if request.diagnoses else "Clinical Consultation"
    med_record = PatientMedicalRecord(
        patient_identity_id=patient["id"],
        source_clinic_id=current_clinic.id,
        consultation_id=consultation.id,
        record_type="Prescription",
        summary=f"Consultation for: {diag_summary}. Rx: {rx_number}",
        author_doctor_name=doc_name,
        record_date=utc_now(),
        is_confidential=False
    )
    db[PatientMedicalRecord.COLLECTION_NAME].insert_one(med_record.to_mongo())

    vitals_dict = {
        "bp": f"{request.systolic_bp}/{request.diastolic_bp} mmHg" if request.systolic_bp else "120/80 mmHg",
        "pulse": f"{request.pulse_rate} bpm" if request.pulse_rate else "72 bpm",
        "weight": f"{request.weight_kg} kg" if request.weight_kg else "N/A"
    }

    age_str = "N/A"
    dob = from_date_str(patient.get("date_of_birth"))
    if dob:
        age_str = str(date.today().year - dob.year)

    pdf_bytes = generate_prescription_pdf(
        clinic_name=current_clinic.name,
        clinic_address=current_clinic.address,
        clinic_phone=current_clinic.phone_number,
        doctor_name=doc_name,
        doctor_qualification="MBBS, MD",
        doctor_reg_no=doc["registration_number"],
        doctor_specialty=doc["specialty"],
        patient_name=patient["full_name"],
        patient_gender=patient.get("gender") or "Male",
        patient_age=age_str,
        clinic_patient_id=clinic_profile["clinic_patient_id"] if clinic_profile else "N/A",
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
    db[Prescription.COLLECTION_NAME].insert_one(prescription.to_mongo())

    doc_record = MedicalDocument(
        patient_identity_id=patient["id"],
        clinic_id=current_clinic.id,
        document_type="prescription_pdf",
        title=f"Prescription - {rx_number}",
        file_path=pdf_url,
        file_size_bytes=len(pdf_bytes),
        mime_type="application/pdf"
    )
    db[MedicalDocument.COLLECTION_NAME].insert_one(doc_record.to_mongo())

    db[Appointment.COLLECTION_NAME].update_one(
        {"id": apt["id"]},
        {"$set": {"status": "Completed", "updated_at": utc_now()}}
    )
    db[PatientQueue.COLLECTION_NAME].update_one(
        {"appointment_id": apt["id"]},
        {"$set": {"status": "Completed", "completed_at": utc_now()}}
    )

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
    db: Database = Depends(get_db)
):
    rx = db[Prescription.COLLECTION_NAME].find_one({
        "$or": [
            {"id": prescription_id},
            {"prescription_number": prescription_id}
        ]
    })
    if not rx:
        raise HTTPException(status_code=404, detail="Prescription not found")

    consultation = db[Consultation.COLLECTION_NAME].find_one({"id": rx["consultation_id"]})
    apt = db[Appointment.COLLECTION_NAME].find_one({"id": consultation["appointment_id"]}) if consultation else None
    clinic = db[Clinic.COLLECTION_NAME].find_one({"id": (apt["clinic_id"] if apt else rx["clinic_id"])})
    doc = db[Doctor.COLLECTION_NAME].find_one({"id": rx["doctor_id"]})
    doc_user = db[User.COLLECTION_NAME].find_one({"id": doc["user_id"]}) if doc else None
    patient = db[PatientIdentity.COLLECTION_NAME].find_one({"id": rx["patient_identity_id"]})
    clinic_profile = db[PatientClinicProfile.COLLECTION_NAME].find_one({"id": apt["clinic_profile_id"]}) if apt else None

    vitals_dict = {
        "bp": f"{consultation['systolic_bp']}/{consultation['diastolic_bp']} mmHg" if consultation and consultation.get("systolic_bp") else "120/80 mmHg",
        "pulse": f"{consultation['pulse_rate']} bpm" if consultation and consultation.get("pulse_rate") else "72 bpm",
        "weight": f"{consultation['weight_kg']} kg" if consultation and consultation.get("weight_kg") else "N/A"
    }

    rx_items = list(db[PrescriptionItem.COLLECTION_NAME].find({"prescription_id": rx["id"]}))
    med_list = [
        {
            "name": item["medicine_name"],
            "dosage": item["dosage"],
            "frequency": item["frequency"],
            "duration": item["duration"],
            "instructions": item["instructions"]
        }
        for item in rx_items
    ]

    diagnoses = list(db[Diagnosis.COLLECTION_NAME].find({"consultation_id": consultation["id"]})) if consultation else []
    follow_up_date = from_date_str(consultation.get("follow_up_date")) if consultation else None

    pdf_bytes = generate_prescription_pdf(
        clinic_name=clinic["name"] if clinic else "ASAL SEHAT Clinic",
        clinic_address=clinic["address"] if clinic else "",
        clinic_phone=clinic["phone_number"] if clinic else "",
        doctor_name=doc_user["full_name"] if doc_user else "Doctor",
        doctor_qualification="MBBS, MD",
        doctor_reg_no=doc["registration_number"] if doc else "",
        doctor_specialty=doc["specialty"] if doc else "",
        patient_name=patient["full_name"] if patient else "Patient",
        patient_gender=(patient.get("gender") if patient else None) or "Male",
        patient_age="35",
        clinic_patient_id=clinic_profile["clinic_patient_id"] if clinic_profile else "N/A",
        prescription_number=rx["prescription_number"],
        date_str=rx["finalised_at"].strftime("%d %b %Y"),
        vitals=vitals_dict,
        diagnoses=[{"name": d["diagnosis_name"], "code": d.get("icd10_code")} for d in diagnoses],
        medications=med_list,
        advice=rx.get("general_advice") or "Take medicines as advised.",
        follow_up=follow_up_date.strftime("%d %b %Y") if follow_up_date else "As needed"
    )

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"inline; filename={rx['prescription_number']}.pdf"}
    )


@router.get("/patient/{patient_identity_id}/records")
def get_patient_records(
    patient_identity_id: str,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Database = Depends(get_db)
):
    records = list(
        db[PatientMedicalRecord.COLLECTION_NAME]
        .find({
            "patient_identity_id": patient_identity_id,
            "source_clinic_id": current_clinic.id
        })
        .sort([("record_date", DESCENDING)])
    )

    return [
        {
            "id": r["id"],
            "record_type": r["record_type"],
            "summary": r["summary"],
            "doctor_name": r["author_doctor_name"],
            "clinic_name": current_clinic.name,
            "date": r["record_date"].strftime("%d %b %Y, %I:%M %p"),
            "is_cross_clinic": False
        }
        for r in records
    ]
