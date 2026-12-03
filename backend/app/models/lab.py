from datetime import datetime
from typing import ClassVar, Optional
from pydantic import Field

from app.database import utc_now
from app.models.base import MongoDocument


class Laboratory(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "laboratories"

    name: str
    code: str
    address: str
    phone_number: str
    email: Optional[str] = None
    license_number: str
    is_verified: bool = True
    integration_mode: str = "MANUAL_FALLBACK"
    created_at: datetime = Field(default_factory=utc_now)


class LaboratoryTest(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "laboratory_tests"

    laboratory_id: str
    test_code: str
    test_name: str
    category: str = "Pathology"
    sample_type: str = "Blood (Serum)"
    turnaround_hours: int = 24
    price: float
    is_active: bool = True


class LaboratoryOrder(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "laboratory_orders"

    order_number: str
    clinic_id: str
    doctor_id: Optional[str] = None
    patient_identity_id: str
    laboratory_id: str

    test_names: str
    clinical_notes: Optional[str] = None
    status: str = "Ordered"
    total_amount: float = 0.0
    ordered_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)


class LabReport(MongoDocument):
    COLLECTION_NAME: ClassVar[str] = "lab_reports"

    order_id: str
    patient_identity_id: str
    report_title: str
    result_summary: str
    is_abnormal: bool = False
    document_url: Optional[str] = None
    released_by: str = "Pathologist"
    released_at: datetime = Field(default_factory=utc_now)
