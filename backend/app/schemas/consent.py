from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel

class ConsentRequestCreate(BaseModel):
    patient_identity_id: str
    source_clinic_id: str
    purpose_of_access: str
    scope_type: str = "all_records" # 'all_records', 'prescriptions_only', 'diagnostics_only'
    expires_in_days: int = 30

class ConsentApproveRequest(BaseModel):
    scope_type: str = "all_records"
    selected_record_ids: Optional[List[str]] = None

class ConsentResponse(BaseModel):
    id: str
    patient_name: str
    source_clinic_name: str
    requesting_clinic_name: str
    purpose_of_access: str
    status: str
    requested_at: datetime
    granted_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None

    class Config:
        from_attributes = True

