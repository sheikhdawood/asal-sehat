from datetime import datetime, date
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.billing import Invoice, InvoiceItem, Payment, Refund, TaxConfiguration
from app.models.clinic import Clinic, ClinicSettings
from app.models.patient import PatientIdentity, PatientClinicProfile
from app.models.appointment import Appointment
from app.models.user import User
from app.schemas.billing import InvoiceCreateRequest, PaymentRecordRequest
from app.api.deps import get_current_user, get_tenant_clinic

router = APIRouter(prefix="/billing", tags=["Billing & Invoices"])

@router.get("/invoices")
def list_invoices(
    status_filter: Optional[str] = Query(None),
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Session = Depends(get_db)
):
    q = db.query(Invoice).filter(Invoice.clinic_id == current_clinic.id)
    if status_filter:
        q = q.filter(Invoice.payment_status == status_filter)

    invoices = q.order_by(Invoice.created_at.desc()).limit(100).all()

    results = []
    for inv in invoices:
        patient = db.query(PatientIdentity).filter(PatientIdentity.id == inv.patient_identity_id).first()
        clinic_prof = db.query(PatientClinicProfile).filter(PatientClinicProfile.id == inv.clinic_profile_id).first()
        results.append({
            "id": inv.id,
            "invoice_number": inv.invoice_number,
            "patient_name": patient.full_name if patient else "N/A",
            "clinic_patient_id": clinic_prof.clinic_patient_id if clinic_prof else "N/A",
            "total_amount": float(inv.total_amount),
            "paid_amount": float(inv.paid_amount),
            "balance_amount": float(inv.balance_amount),
            "payment_status": inv.payment_status,
            "created_at": inv.created_at.strftime("%Y-%m-%d %I:%M %p")
        })

    return results

@router.post("/invoices")
def create_invoice(
    request: InvoiceCreateRequest,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Creates sequential, clinic-specific invoice, calculates subtotal, taxes, discounts,
    and optionally records instant payment collection.
    """
    settings = db.query(ClinicSettings).filter(ClinicSettings.clinic_id == current_clinic.id).first()
    counter = (settings.current_invoice_counter + 1) if settings else (db.query(Invoice).filter(Invoice.clinic_id == current_clinic.id).count() + 101)
    if settings:
        settings.current_invoice_counter = counter

    year_str = date.today().strftime("%Y")
    invoice_number = f"{current_clinic.registration_code}/{year_str}/{counter:06d}"

    # Calculate item totals
    subtotal = 0.0
    total_tax = 0.0
    total_discount = 0.0

    items_to_create = []
    for it in request.items:
        line_subtotal = it.unit_price * it.quantity
        line_discount = it.discount_amount
        taxable_amt = max(0.0, line_subtotal - line_discount)
        line_tax = taxable_amt * (it.tax_rate_percent / 100.0)
        line_total = taxable_amt + line_tax

        subtotal += line_subtotal
        total_discount += line_discount
        total_tax += line_tax

        items_to_create.append({
            "item_type": it.item_type,
            "description": it.description,
            "unit_price": it.unit_price,
            "quantity": it.quantity,
            "discount_amount": line_discount,
            "tax_rate_percent": it.tax_rate_percent,
            "tax_amount": line_tax,
            "total_price": line_total
        })

    total_amount = max(0.0, subtotal - total_discount + total_tax)

    invoice = Invoice(
        invoice_number=invoice_number,
        clinic_id=current_clinic.id,
        patient_identity_id=request.patient_identity_id,
        clinic_profile_id=request.clinic_profile_id,
        appointment_id=request.appointment_id,
        subtotal=subtotal,
        discount_amount=total_discount,
        tax_amount=total_tax,
        total_amount=total_amount,
        paid_amount=0.0,
        balance_amount=total_amount,
        payment_status="Unpaid",
        notes=request.notes
    )
    db.add(invoice)
    db.flush()

    for it_dict in items_to_create:
        inv_item = InvoiceItem(
            invoice_id=invoice.id,
            **it_dict
        )
        db.add(inv_item)

    # If receptionist chose to record immediate payment
    payment_record = None
    if request.auto_record_payment and total_amount > 0:
        rcp_count = db.query(Payment).join(Invoice).filter(Invoice.clinic_id == current_clinic.id).count() + 1
        rcp_number = f"RCP-{current_clinic.registration_code}-{year_str}-{rcp_count:05d}"

        payment = Payment(
            receipt_number=rcp_number,
            invoice_id=invoice.id,
            amount=total_amount,
            payment_method=request.payment_method or "Cash",
            transaction_reference=request.transaction_reference,
            collected_by_user_id=current_user.id,
            notes="Collected at billing counter",
            payment_date=datetime.utcnow()
        )
        db.add(payment)
        
        invoice.paid_amount = total_amount
        invoice.balance_amount = 0.0
        invoice.payment_status = "Paid"

        # Update appointment payment status if linked
        if request.appointment_id:
            apt = db.query(Appointment).filter(Appointment.id == request.appointment_id).first()
            if apt:
                apt.is_paid = True

        payment_record = {
            "receipt_number": rcp_number,
            "amount": total_amount,
            "method": request.payment_method
        }

    # Update patient clinic profile outstanding balance
    clinic_prof = db.query(PatientClinicProfile).filter(PatientClinicProfile.id == request.clinic_profile_id).first()
    if clinic_prof:
        clinic_prof.outstanding_balance = int(invoice.balance_amount)

    db.commit()

    return {
        "success": True,
        "invoice_id": invoice.id,
        "invoice_number": invoice.invoice_number,
        "subtotal": float(invoice.subtotal),
        "total_amount": float(invoice.total_amount),
        "paid_amount": float(invoice.paid_amount),
        "balance_amount": float(invoice.balance_amount),
        "payment_status": invoice.payment_status,
        "payment": payment_record
    }

@router.post("/invoices/{invoice_id}/payments")
def record_payment(
    invoice_id: str,
    request: PaymentRecordRequest,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    inv = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.clinic_id == current_clinic.id
    ).first()

    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")

    if inv.balance_amount <= 0:
        raise HTTPException(status_code=400, detail="Invoice is already fully paid")

    pay_amount = min(float(inv.balance_amount), request.amount)
    
    year_str = date.today().strftime("%Y")
    rcp_count = db.query(Payment).join(Invoice).filter(Invoice.clinic_id == current_clinic.id).count() + 1
    rcp_number = f"RCP-{current_clinic.registration_code}-{year_str}-{rcp_count:05d}"

    payment = Payment(
        receipt_number=rcp_number,
        invoice_id=inv.id,
        amount=pay_amount,
        payment_method=request.payment_method,
        transaction_reference=request.transaction_reference,
        collected_by_user_id=current_user.id,
        notes=request.notes,
        payment_date=datetime.utcnow()
    )
    db.add(payment)

    inv.paid_amount = float(inv.paid_amount) + pay_amount
    inv.balance_amount = float(inv.total_amount) - float(inv.paid_amount)

    if inv.balance_amount <= 0:
        inv.payment_status = "Paid"
        if inv.appointment:
            inv.appointment.is_paid = True
    else:
        inv.payment_status = "Partially Paid"

    # Update profile balance
    clinic_prof = db.query(PatientClinicProfile).filter(PatientClinicProfile.id == inv.clinic_profile_id).first()
    if clinic_prof:
        clinic_prof.outstanding_balance = int(inv.balance_amount)

    db.commit()

    return {
        "success": True,
        "receipt_number": rcp_number,
        "paid_amount": pay_amount,
        "remaining_balance": float(inv.balance_amount),
        "payment_status": inv.payment_status
    }

@router.get("/invoices/{invoice_id}")
def get_invoice_detail(
    invoice_id: str,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Session = Depends(get_db)
):
    inv = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.clinic_id == current_clinic.id
    ).first()

    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")

    patient = db.query(PatientIdentity).filter(PatientIdentity.id == inv.patient_identity_id).first()
    clinic_prof = db.query(PatientClinicProfile).filter(PatientClinicProfile.id == inv.clinic_profile_id).first()

    items = [
        {
            "id": it.id,
            "item_type": it.item_type,
            "description": it.description,
            "unit_price": float(it.unit_price),
            "quantity": it.quantity,
            "discount_amount": float(it.discount_amount),
            "tax_rate_percent": it.tax_rate_percent,
            "total_price": float(it.total_price)
        }
        for it in inv.items
    ]

    payments = [
        {
            "id": p.id,
            "receipt_number": p.receipt_number,
            "amount": float(p.amount),
            "payment_method": p.payment_method,
            "transaction_reference": p.transaction_reference,
            "date": p.payment_date.strftime("%Y-%m-%d %I:%M %p")
        }
        for p in inv.payments
    ]

    return {
        "id": inv.id,
        "invoice_number": inv.invoice_number,
        "clinic_name": current_clinic.name,
        "clinic_address": current_clinic.address,
        "clinic_phone": current_clinic.phone_number,
        "patient_name": patient.full_name if patient else "N/A",
        "patient_phone": patient.phone_number if patient else "N/A",
        "clinic_patient_id": clinic_prof.clinic_patient_id if clinic_prof else "N/A",
        "subtotal": float(inv.subtotal),
        "discount_amount": float(inv.discount_amount),
        "tax_amount": float(inv.tax_amount),
        "total_amount": float(inv.total_amount),
        "paid_amount": float(inv.paid_amount),
        "balance_amount": float(inv.balance_amount),
        "payment_status": inv.payment_status,
        "created_at": inv.created_at.strftime("%d %b %Y, %I:%M %p"),
        "items": items,
        "payments": payments
    }

