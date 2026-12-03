from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pymongo import DESCENDING, ReturnDocument
from pymongo.database import Database

from app.database import get_db, utc_now
from app.models.billing import Invoice, InvoiceItem, Payment
from app.models.clinic import Clinic, ClinicSettings
from app.models.patient import PatientIdentity, PatientClinicProfile
from app.models.appointment import Appointment
from app.models.user import User
from app.schemas.billing import InvoiceCreateRequest, PaymentRecordRequest
from app.api.deps import get_current_user, get_tenant_clinic

router = APIRouter(prefix="/billing", tags=["Billing & Invoices"])


def _next_receipt_number(db: Database, clinic: Clinic, year_str: str) -> str:
    clinic_inv_ids = [
        inv["id"]
        for inv in db[Invoice.COLLECTION_NAME].find({"clinic_id": clinic.id}, {"id": 1})
    ]
    rcp_count = (
        db[Payment.COLLECTION_NAME].count_documents({"invoice_id": {"$in": clinic_inv_ids}}) + 1
        if clinic_inv_ids
        else 1
    )
    return f"RCP-{clinic.registration_code}-{year_str}-{rcp_count:05d}"


@router.get("/invoices")
def list_invoices(
    status_filter: Optional[str] = Query(None),
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Database = Depends(get_db)
):
    q_filter: dict = {"clinic_id": current_clinic.id}
    if status_filter:
        q_filter["payment_status"] = status_filter

    invoices = list(
        db[Invoice.COLLECTION_NAME]
        .find(q_filter)
        .sort([("created_at", DESCENDING)])
        .limit(100)
    )

    ident_ids = list({inv["patient_identity_id"] for inv in invoices})
    prof_ids = list({inv["clinic_profile_id"] for inv in invoices})
    idents_by_id = {i["id"]: i for i in db[PatientIdentity.COLLECTION_NAME].find({"id": {"$in": ident_ids}})} if ident_ids else {}
    profs_by_id = {p["id"]: p for p in db[PatientClinicProfile.COLLECTION_NAME].find({"id": {"$in": prof_ids}})} if prof_ids else {}

    results = []
    for inv in invoices:
        patient = idents_by_id.get(inv["patient_identity_id"])
        clinic_prof = profs_by_id.get(inv["clinic_profile_id"])
        results.append({
            "id": inv["id"],
            "invoice_number": inv["invoice_number"],
            "patient_name": patient["full_name"] if patient else "N/A",
            "clinic_patient_id": clinic_prof["clinic_patient_id"] if clinic_prof else "N/A",
            "total_amount": float(inv["total_amount"]),
            "paid_amount": float(inv["paid_amount"]),
            "balance_amount": float(inv["balance_amount"]),
            "payment_status": inv["payment_status"],
            "created_at": inv["created_at"].strftime("%Y-%m-%d %I:%M %p")
        })

    return results


@router.post("/invoices")
def create_invoice(
    request: InvoiceCreateRequest,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    current_user: User = Depends(get_current_user),
    db: Database = Depends(get_db)
):
    updated_settings = db[ClinicSettings.COLLECTION_NAME].find_one_and_update(
        {"clinic_id": current_clinic.id},
        {"$inc": {"current_invoice_counter": 1}},
        return_document=ReturnDocument.AFTER
    )
    counter = (
        updated_settings["current_invoice_counter"]
        if updated_settings
        else db[Invoice.COLLECTION_NAME].count_documents({"clinic_id": current_clinic.id}) + 101
    )

    year_str = date.today().strftime("%Y")
    invoice_number = f"{current_clinic.registration_code}/{year_str}/{counter:06d}"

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

    payment_record = None
    if request.auto_record_payment and total_amount > 0:
        rcp_number = _next_receipt_number(db, current_clinic, year_str)
        payment = Payment(
            receipt_number=rcp_number,
            invoice_id=invoice.id,
            clinic_id=current_clinic.id,
            amount=total_amount,
            payment_method=request.payment_method or "Cash",
            transaction_reference=request.transaction_reference,
            collected_by_user_id=current_user.id,
            notes="Collected at billing counter",
            payment_date=utc_now()
        )
        db[Payment.COLLECTION_NAME].insert_one(payment.to_mongo())

        invoice.paid_amount = total_amount
        invoice.balance_amount = 0.0
        invoice.payment_status = "Paid"

        if request.appointment_id:
            db[Appointment.COLLECTION_NAME].update_one(
                {"id": request.appointment_id},
                {"$set": {"is_paid": True, "updated_at": utc_now()}}
            )

        payment_record = {
            "receipt_number": rcp_number,
            "amount": total_amount,
            "method": request.payment_method
        }

    db[Invoice.COLLECTION_NAME].insert_one(invoice.to_mongo())

    if items_to_create:
        db[InvoiceItem.COLLECTION_NAME].insert_many([
            InvoiceItem(invoice_id=invoice.id, **it_dict).to_mongo()
            for it_dict in items_to_create
        ])

    db[PatientClinicProfile.COLLECTION_NAME].update_one(
        {"id": request.clinic_profile_id},
        {"$set": {"outstanding_balance": int(invoice.balance_amount)}}
    )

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
    db: Database = Depends(get_db)
):
    inv = db[Invoice.COLLECTION_NAME].find_one({
        "id": invoice_id,
        "clinic_id": current_clinic.id
    })

    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")

    if float(inv["balance_amount"]) <= 0:
        raise HTTPException(status_code=400, detail="Invoice is already fully paid")

    pay_amount = min(float(inv["balance_amount"]), request.amount)
    year_str = date.today().strftime("%Y")
    rcp_number = _next_receipt_number(db, current_clinic, year_str)

    payment = Payment(
        receipt_number=rcp_number,
        invoice_id=inv["id"],
        clinic_id=current_clinic.id,
        amount=pay_amount,
        payment_method=request.payment_method,
        transaction_reference=request.transaction_reference,
        collected_by_user_id=current_user.id,
        notes=request.notes,
        payment_date=utc_now()
    )
    db[Payment.COLLECTION_NAME].insert_one(payment.to_mongo())

    new_paid = float(inv["paid_amount"]) + pay_amount
    new_balance = float(inv["total_amount"]) - new_paid
    new_status = "Paid" if new_balance <= 0 else "Partially Paid"

    db[Invoice.COLLECTION_NAME].update_one(
        {"id": inv["id"]},
        {"$set": {
            "paid_amount": new_paid,
            "balance_amount": new_balance,
            "payment_status": new_status,
            "updated_at": utc_now()
        }}
    )

    if new_balance <= 0 and inv.get("appointment_id"):
        db[Appointment.COLLECTION_NAME].update_one(
            {"id": inv["appointment_id"]},
            {"$set": {"is_paid": True, "updated_at": utc_now()}}
        )

    db[PatientClinicProfile.COLLECTION_NAME].update_one(
        {"id": inv["clinic_profile_id"]},
        {"$set": {"outstanding_balance": int(new_balance)}}
    )

    return {
        "success": True,
        "receipt_number": rcp_number,
        "paid_amount": pay_amount,
        "remaining_balance": float(new_balance),
        "payment_status": new_status
    }


@router.get("/invoices/{invoice_id}")
def get_invoice_detail(
    invoice_id: str,
    current_clinic: Clinic = Depends(get_tenant_clinic),
    db: Database = Depends(get_db)
):
    inv = db[Invoice.COLLECTION_NAME].find_one({
        "id": invoice_id,
        "clinic_id": current_clinic.id
    })

    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")

    patient = db[PatientIdentity.COLLECTION_NAME].find_one({"id": inv["patient_identity_id"]})
    clinic_prof = db[PatientClinicProfile.COLLECTION_NAME].find_one({"id": inv["clinic_profile_id"]})

    inv_items = list(db[InvoiceItem.COLLECTION_NAME].find({"invoice_id": inv["id"]}))
    items = [
        {
            "id": it["id"],
            "item_type": it["item_type"],
            "description": it["description"],
            "unit_price": float(it["unit_price"]),
            "quantity": it["quantity"],
            "discount_amount": float(it["discount_amount"]),
            "tax_rate_percent": it["tax_rate_percent"],
            "total_price": float(it["total_price"])
        }
        for it in inv_items
    ]

    inv_payments = list(db[Payment.COLLECTION_NAME].find({"invoice_id": inv["id"]}))
    payments = [
        {
            "id": p["id"],
            "receipt_number": p["receipt_number"],
            "amount": float(p["amount"]),
            "payment_method": p["payment_method"],
            "transaction_reference": p.get("transaction_reference"),
            "date": p["payment_date"].strftime("%Y-%m-%d %I:%M %p")
        }
        for p in inv_payments
    ]

    return {
        "id": inv["id"],
        "invoice_number": inv["invoice_number"],
        "clinic_name": current_clinic.name,
        "clinic_address": current_clinic.address,
        "clinic_phone": current_clinic.phone_number,
        "patient_name": patient["full_name"] if patient else "N/A",
        "patient_phone": patient["phone_number"] if patient else "N/A",
        "clinic_patient_id": clinic_prof["clinic_patient_id"] if clinic_prof else "N/A",
        "subtotal": float(inv["subtotal"]),
        "discount_amount": float(inv["discount_amount"]),
        "tax_amount": float(inv["tax_amount"]),
        "total_amount": float(inv["total_amount"]),
        "paid_amount": float(inv["paid_amount"]),
        "balance_amount": float(inv["balance_amount"]),
        "payment_status": inv["payment_status"],
        "created_at": inv["created_at"].strftime("%d %b %Y, %I:%M %p"),
        "items": items,
        "payments": payments
    }
