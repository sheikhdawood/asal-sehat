from datetime import datetime
from typing import ClassVar, Optional
from pydantic import Field

from app.database import utc_now
from app.models.base import MongoDocument


class Invoice(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "invoices"

    invoice_number: str
    clinic_id: str
    patient_identity_id: str
    clinic_profile_id: str
    appointment_id: Optional[str] = None

    subtotal: float = 0.0
    discount_amount: float = 0.0
    tax_amount: float = 0.0
    total_amount: float = 0.0
    paid_amount: float = 0.0
    balance_amount: float = 0.0

    payment_status: str = "Unpaid"
    due_date: Optional[datetime] = None
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class InvoiceItem(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "invoice_items"

    invoice_id: str
    item_type: str = "Consultation"
    description: str
    sac_code: Optional[str] = "999312"
    unit_price: float
    quantity: int = 1
    discount_amount: float = 0.0
    tax_rate_percent: float = 0.0
    tax_amount: float = 0.0
    total_price: float


class Payment(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "payments"

    receipt_number: str
    invoice_id: str
    clinic_id: Optional[str] = None
    amount: float
    payment_method: str = "Cash"
    transaction_reference: Optional[str] = None
    collected_by_user_id: Optional[str] = None
    notes: Optional[str] = None
    payment_date: datetime = Field(default_factory=utc_now)


class Refund(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "refunds"

    invoice_id: str
    payment_id: Optional[str] = None
    amount: float
    reason: str
    processed_by_user_id: Optional[str] = None
    processed_at: datetime = Field(default_factory=utc_now)


class TaxConfiguration(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "tax_configurations"

    clinic_id: str
    service_type: str
    gst_rate_percent: float = 0.0
    sac_code: str = "999312"
    description: Optional[str] = None
    is_active: bool = True
