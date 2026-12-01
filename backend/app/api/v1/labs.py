from datetime import datetime, date
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.lab import Laboratory, LaboratoryTest, LaboratoryOrder, LabReport
from app.models.clinic import Clinic
from app.models.patient import PatientIdentity
from app.models.clinical import PatientMedicalRecord
from app.models.user import User
from app.api.deps import get_current_user, get_tenant_clinic

router = APIRouter(prefix="/labs", tags=["Laboratory Integration"])

@router.get("/")
def list_laboratories(db: Session = Depends(get_db)):
    labs = db.query(Laboratory).filter(Laboratory.is_verified == True).all()
    return [
        {
            "id": l.id,
            "name": l.name,
            "code": l.code,
            "address": l.address,
            "phone_number": l.phone_number,
            "integration_mode": l.integration_mode,
            "tests_count": len(l.tests)
        }
        for l in labs
    ]

@router.get("/{lab_id}/tests")
def get_lab_tests(lab_id: str, db: Session = Depends(get_db)):
    tests = db.query(LaboratoryTest).filter(
        LaboratoryTest.laboratory_id == lab_id,
        LaboratoryTest.is_active == True
    ).all()
    return [
        {
            "id": t.id,
            "test_code": t.test_code,
            "test_name": t.test_name,
            "category": t.category,
            "sample_type": t.sample_type,
            "turnaround_hours": t.turnaround_hours,
            "price": float(t.price)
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
    db: Session = Depends(get_db)
):
    lab = db.query(Laboratory).filter(Laboratory.id == laboratory_id).first()
    if not lab:
        raise HTTPException(status_code=404, detail="Laboratory not found")

    tests = db.query(LaboratoryTest).filter(LaboratoryTest.id.in_(test_ids)).all()
    if not tests:
        raise HTTPException(status_code=400, detail="No valid tests selected")

    test_names_str = ", ".join([t.test_name for t in tests])
    total_amount = sum([float(t.price) for t in tests])

    count = db.query(LaboratoryOrder).count() + 1
    order_number = f"LBO-{date.today().strftime('%Y%m')}-{count:04d}"

    order = LaboratoryOrder(
        order_number=order_number,
        clinic_id=current_clinic.id,
        patient_identity_id=patient_identity_id,
        laboratory_id=lab.id,
        test_names=test_names_str,
        clinical_notes=clinical_notes,
        status="Ordered",
        total_amount=total_amount,
        ordered_at=datetime.utcnow()
    )
    db.add(order)
    db.commit()

    return {
        "success": True,
        "order_id": order.id,
        "order_number": order.order_number,
        "tests": test_names_str,
        "total_amount": total_amount,
        "status": order.status,
        "integration_mode": lab.integration_mode,
        "message": f"Order dispatched to {lab.name}."
    }

@router.post("/orders/{order_id}/attach-report")
def attach_lab_report(
    order_id: str,
    report_title: str,
    result_summary: str,
    is_abnormal: bool = False,
    document_url: Optional[str] = None,
    released_by: str = "Pathologist, Valley PathLabs",
    db: Session = Depends(get_db)
):
    """
    Lab integration adapter or manual fallback workflow:
    Attaches diagnostic report to order and synchronizes into patient's longitudinal record.
    """
    order = db.query(LaboratoryOrder).filter(LaboratoryOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Lab order not found")

    report = LabReport(
        order_id=order.id,
        patient_identity_id=order.patient_identity_id,
        report_title=report_title,
        result_summary=result_summary,
        is_abnormal=is_abnormal,
        document_url=document_url,
        released_by=released_by,
        released_at=datetime.utcnow()
    )
    db.add(report)

    order.status = "Report Ready"

    # Add to longitudinal record
    med_record = PatientMedicalRecord(
        patient_identity_id=order.patient_identity_id,
        source_clinic_id=order.clinic_id,
        record_type="Lab Report",
        summary=f"Diagnostic Report: {report_title}. Result: {result_summary}",
        author_doctor_name=released_by,
        record_date=datetime.utcnow(),
        is_confidential=False
    )
    db.add(med_record)
    db.commit()

    return {
        "success": True,
        "report_id": report.id,
        "status": "Report Ready",
        "message": "Report successfully attached and archived to patient health records."
    }

