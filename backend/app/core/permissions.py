from enum import Enum
from typing import List, Set

class Permission(str, Enum):
    # Patient permissions
    PATIENTS_READ = "patients:read"
    PATIENTS_CREATE = "patients:create"
    PATIENTS_UPDATE = "patients:update"
    
    # Appointments & Queue
    APPOINTMENTS_READ = "appointments:read"
    APPOINTMENTS_MANAGE = "appointments:manage"
    QUEUE_MANAGE = "queue:manage"
    
    # Clinical & Prescriptions
    CLINICAL_RECORDS_READ = "clinical:read"
    CLINICAL_RECORDS_WRITE = "clinical:write"
    PRESCRIPTIONS_CREATE = "prescriptions:create"
    PRESCRIPTIONS_FINALISE = "prescriptions:finalise"
    
    # Billing & Financial
    BILLING_READ = "billing:read"
    BILLING_CREATE = "billing:create"
    PAYMENT_COLLECT = "payment:collect"
    REFUND_PROCESS = "refund:process"
    
    # Clinic Admin
    CLINIC_SETTINGS_MANAGE = "clinic:settings:manage"
    CLINIC_STAFF_MANAGE = "clinic:staff:manage"
    CLINIC_REPORTS_READ = "clinic:reports:read"
    
    # Cross-Clinic & Consent
    CONSENT_REQUEST = "consent:request"
    CONSENT_MANAGE = "consent:manage"
    
    # Platform / Super Admin
    PLATFORM_ADMIN = "platform:admin"

ROLE_PERMISSIONS = {
    "Super Admin": [p.value for p in Permission],
    "Clinic Owner": [
        Permission.PATIENTS_READ.value, Permission.PATIENTS_CREATE.value, Permission.PATIENTS_UPDATE.value,
        Permission.APPOINTMENTS_READ.value, Permission.APPOINTMENTS_MANAGE.value, Permission.QUEUE_MANAGE.value,
        Permission.CLINICAL_RECORDS_READ.value,
        Permission.BILLING_READ.value, Permission.BILLING_CREATE.value, Permission.PAYMENT_COLLECT.value, Permission.REFUND_PROCESS.value,
        Permission.CLINIC_SETTINGS_MANAGE.value, Permission.CLINIC_STAFF_MANAGE.value, Permission.CLINIC_REPORTS_READ.value,
        Permission.CONSENT_REQUEST.value
    ],
    "Clinic Administrator": [
        Permission.PATIENTS_READ.value, Permission.PATIENTS_CREATE.value, Permission.PATIENTS_UPDATE.value,
        Permission.APPOINTMENTS_READ.value, Permission.APPOINTMENTS_MANAGE.value, Permission.QUEUE_MANAGE.value,
        Permission.BILLING_READ.value, Permission.BILLING_CREATE.value, Permission.PAYMENT_COLLECT.value,
        Permission.CLINIC_STAFF_MANAGE.value, Permission.CLINIC_REPORTS_READ.value,
        Permission.CONSENT_REQUEST.value
    ],
    "Receptionist": [
        Permission.PATIENTS_READ.value, Permission.PATIENTS_CREATE.value, Permission.PATIENTS_UPDATE.value,
        Permission.APPOINTMENTS_READ.value, Permission.APPOINTMENTS_MANAGE.value, Permission.QUEUE_MANAGE.value,
        Permission.BILLING_READ.value, Permission.BILLING_CREATE.value, Permission.PAYMENT_COLLECT.value,
        Permission.CONSENT_REQUEST.value
    ],
    "Doctor": [
        Permission.PATIENTS_READ.value,
        Permission.APPOINTMENTS_READ.value, Permission.QUEUE_MANAGE.value,
        Permission.CLINICAL_RECORDS_READ.value, Permission.CLINICAL_RECORDS_WRITE.value,
        Permission.PRESCRIPTIONS_CREATE.value, Permission.PRESCRIPTIONS_FINALISE.value,
        Permission.CONSENT_REQUEST.value
    ],
    "Billing Operator": [
        Permission.PATIENTS_READ.value,
        Permission.BILLING_READ.value, Permission.BILLING_CREATE.value, Permission.PAYMENT_COLLECT.value,
        Permission.CLINIC_REPORTS_READ.value
    ],
    "Patient": [
        Permission.PATIENTS_READ.value,
        Permission.APPOINTMENTS_READ.value,
        Permission.CLINICAL_RECORDS_READ.value,
        Permission.CONSENT_MANAGE.value
    ]
}

