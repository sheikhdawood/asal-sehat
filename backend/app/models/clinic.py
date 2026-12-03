from datetime import datetime
from typing import ClassVar, Optional
from pydantic import Field

from app.database import utc_now
from app.models.base import MongoDocument


class Clinic(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "clinics"

    name: str
    registration_code: str  # e.g. "KHO", "DMC"
    email: Optional[str] = None
    phone_number: str
    address: str
    city: str = "Srinagar"
    state: str = "Jammu & Kashmir"
    postal_code: Optional[str] = None
    logo_url: Optional[str] = None
    website: Optional[str] = None
    is_active: bool = True
    is_verified: bool = True
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class ClinicBranch(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "clinic_branches"

    clinic_id: str
    name: str
    phone_number: Optional[str] = None
    address: str
    is_main: bool = False
    is_active: bool = True
    created_at: datetime = Field(default_factory=utc_now)


class ClinicStaff(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "clinic_staff"

    user_id: str
    clinic_id: str
    role_title: str
    department: Optional[str] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=utc_now)


class ClinicSubscription(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "clinic_subscriptions"

    clinic_id: str
    plan_tier: str  # 'Basic', 'Growth', 'Premium'
    monthly_price: float
    status: str = "active"
    starts_at: datetime = Field(default_factory=utc_now)
    renews_at: datetime
    created_at: datetime = Field(default_factory=utc_now)


class ClinicSettings(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "clinic_settings"

    clinic_id: str
    patient_id_prefix: str = "KHO-"
    invoice_number_prefix: str = "INV-KHO-"
    current_patient_counter: int = 100
    current_invoice_counter: int = 100
    sms_notifications_enabled: bool = True
    consultation_buffer_minutes: int = 10
    gstin: Optional[str] = None


class ClinicService(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "clinic_services"

    clinic_id: str
    name: str
    category: str = "Consultation"
    price: float
    tax_rate_percent: float = 0.0
    is_active: bool = True
    created_at: datetime = Field(default_factory=utc_now)
