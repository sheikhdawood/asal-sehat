from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field

class InvoiceItemInput(BaseModel):
    item_type: str = "Consultation" # 'Consultation', 'Procedure', 'Service', 'Lab'
    description: str
    unit_price: float
    quantity: int = 1
    discount_amount: float = 0.0
    tax_rate_percent: float = 0.0

class InvoiceCreateRequest(BaseModel):
    patient_identity_id: str
    clinic_profile_id: str
    appointment_id: Optional[str] = None
    items: List[InvoiceItemInput]
    notes: Optional[str] = None
    auto_record_payment: bool = False
    payment_method: Optional[str] = "Cash" # 'Cash', 'UPI', 'Card', 'Bank Transfer'
    transaction_reference: Optional[str] = None

class PaymentRecordRequest(BaseModel):
    amount: float
    payment_method: str = "Cash"
    transaction_reference: Optional[str] = None
    notes: Optional[str] = None

class InvoiceResponse(BaseModel):
    id: str
    invoice_number: str
    patient_name: str
    clinic_patient_id: str
    subtotal: float
    discount_amount: float
    tax_amount: float
    total_amount: float
    paid_amount: float
    balance_amount: float
    payment_status: str
    created_at: datetime

    class Config:
        from_attributes = True

