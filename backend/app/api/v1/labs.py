from datetime import date
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException
from pymongo.database import Database

from app.database import get_db, utc_now
from app.models.lab import Laboratory, LaboratoryTest, LaboratoryOrder, LabReport
from app.models.clinic import Clinic
from app.models.clinical import PatientMedicalRecord
from app.models.user import User
from app.api.deps import get_current_user, get_tenant_clinic

router = APIRouter(prefix="/labs", tags=["Laboratory Integration"])


@router.get("/")
def list_laboratories(db: Database = Depends(get_db)):
    labs = list(db[Laboratory.COLLECTION_NAME].find({"is_verified": True}))
    return [
        {
            "id": l["id"],
            "name": l["name"],
            "code": l["code"],
            "address": l["address"],
            "phone_number": l["phone_number"],
            "integration_mode": l["integration_mode"],
            "tests_count": db[LaboratoryTest.COLLECTION_NAME].count_documents({"laboratory_id": l["id"]})
        }
        for l in labs
    ]


@router.get("/{lab_id}/tests")
def get_lab_tests(lab_id: str, db: Database = Depends(get_db)):
    tests = list(db[LaboratoryTest.COLLECTION_NAME].find({
        "laboratory_id": lab_id,
        "is_active": True
    }))
    return [
        {
            "id": t["id"],
            "test_code": t["test_code"],
            "test_name": t["test_name"],
            "category": t["category"],
            "sample_type": t["sample_type"],
            "turnaround_hours": t["turnaround_hours"],
            "price": float(t["price"])
        }
        for t in tests
    ]


@router.post("/orders")
def create_lab_order(
    patient_identity_id: str,
    laboratory_id: str,
    test_ids: List[str],
    clinical_notes: Optional[str] = None,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    lab = db[Laboratory.COLLECTION_NAME].find_one({"id": laboratory_id})
    if not lab:
        raise HTTPException(status_code=404, detail="Laboratory not found")

    tests = list(db[LaboratoryTest.COLLECTION_NAME].find({"id": {"$in": test_ids}}))
    if not tests:
        raise HTTPException(status_code=400, detail="No valid tests selected")

    test_names_str = ", ".join([t["test_name"] for t in tests])
    total_amount = sum([float(t["price"]) for t in tests])

    count = db[LaboratoryOrder.COLLECTION_NAME].count_documents({}) + 1
    order_number = f"LBO-{date.today().strftime('%Y%m')}-{count:04d}"

    order = LaboratoryOrder(
        order_number=order_number,
        clinic_id=current_clinic.id,
        patient_identity_id=patient_identity_id,
        laboratory_id=lab["id"],
        test_names=test_names_str,
        clinical_notes=clinical_notes,
        status="Ordered",
        total_amount=total_amount,
        ordered_at=utc_now()
    )
    db[LaboratoryOrder.COLLECTION_NAME].insert_one(order.to_mongo())

    return {
        "success": True,
        "order_id": order.id,
        "order_number": order.order_number,
        "tests": test_names_str,
        "total_amount": total_amount,
        "status": order.status,
        "integration_mode": lab["integration_mode"],
        "message": f"Order dispatched to {lab['name']}."
    }


@router.post("/orders/{order_id}/attach-report")
def attach_lab_report(
    order_id: str,
    report_title: str,
    result_summary: str,
    is_abnormal: bool = False,
    document_url: Optional[str] = None,
    released_by: str = "Pathologist, Valley PathLabs",
    db: Database = Depends(get_db)
):
    order = db[LaboratoryOrder.COLLECTION_NAME].find_one({"id": order_id})
    if not order:
        raise HTTPException(status_code=404, detail="Lab order not found")

    report = LabReport(
        order_id=order["id"],
        patient_identity_id=order["patient_identity_id"],
        report_title=report_title,
        result_summary=result_summary,
        is_abnormal=is_abnormal,
        document_url=document_url,
        released_by=released_by,
        released_at=utc_now()
    )
    db[LabReport.COLLECTION_NAME].insert_one(report.to_mongo())

    db[LaboratoryOrder.COLLECTION_NAME].update_one(
        {"id": order["id"]},
        {"$set": {"status": "Report Ready", "updated_at": utc_now()}}
    )

    med_record = PatientMedicalRecord(
        patient_identity_id=order["patient_identity_id"],
        source_clinic_id=order["clinic_id"],
        record_type="Lab Report",
        summary=f"Diagnostic Report: {report_title}. Result: {result_summary}",
        author_doctor_name=released_by,
        record_date=utc_now(),
        is_confidential=False
    )
    db[PatientMedicalRecord.COLLECTION_NAME].insert_one(med_record.to_mongo())

    return {
        "success": True,
        "report_id": report.id,
        "status": "Report Ready",
        "message": "Report successfully attached and archived to patient health records."
    }
