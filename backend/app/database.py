import os
import uuid
from datetime import datetime, date, time
from typing import Optional, Generator, Any
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.database import Database

from app.config import settings, IS_VERCEL

_client: Optional[MongoClient] = None
_indexes_created: bool = False


def new_id() -> str:
    return str(uuid.uuid4())


def utc_now() -> datetime:
    return datetime.utcnow()


def to_date_str(val: Optional[Any]) -> Optional[str]:
    if val is None:
        return None
    if isinstance(val, datetime):
        return val.date().isoformat()
    if isinstance(val, date):
        return val.isoformat()
    return str(val)


def from_date_str(val: Optional[Any]) -> Optional[date]:
    if val is None:
        return None
    if isinstance(val, datetime):
        return val.date()
    if isinstance(val, date):
        return val
    return date.fromisoformat(str(val))


def to_time_str(val: Optional[Any]) -> Optional[str]:
    if val is None:
        return None
    if isinstance(val, time):
        return val.strftime("%H:%M:%S")
    return str(val)


def from_time_str(val: Optional[Any]) -> Optional[time]:
    if val is None:
        return None
    if isinstance(val, time):
        return val
    s = str(val)
    parts = s.split(":")
    return time(int(parts[0]), int(parts[1]), int(parts[2]) if len(parts) > 2 else 0)


def get_mongo_client() -> MongoClient:
    global _client
    if _client is None:
        uri = settings.MONGODB_URI
        if uri.startswith("mongomock://"):
            import mongomock
            _client = mongomock.MongoClient()
        else:
            client_kwargs = {
                "maxPoolSize": 10 if IS_VERCEL else 50,
                "serverSelectionTimeoutMS": 5000,
                "connectTimeoutMS": 5000,
                "socketTimeoutMS": 15000,
                "retryWrites": True,
            }
            if uri.startswith("mongodb+srv://") or "tls=true" in uri.lower() or "ssl=true" in uri.lower():
                import certifi
                client_kwargs["tlsCAFile"] = certifi.where()
            _client = MongoClient(uri, **client_kwargs)
    return _client


def reset_mongo_client() -> None:
    """Resets cached MongoClient (useful when reconfiguring URI in tests)."""
    global _client, _indexes_created
    if _client is not None:
        try:
            _client.close()
        except Exception:
            pass
    _client = None
    _indexes_created = False


def get_database() -> Database:
    client = get_mongo_client()
    db = client[settings.MONGODB_DB_NAME]
    ensure_indexes(db)
    return db


def ensure_indexes(db: Database) -> None:
    global _indexes_created
    if _indexes_created:
        return
    try:
        db["users"].create_index([("phone_number", ASCENDING)], unique=True)
        db["users"].create_index([("email", ASCENDING)], unique=True, sparse=True)
        db["roles"].create_index([("name", ASCENDING)], unique=True)
        db["user_roles"].create_index([("user_id", ASCENDING)])
        db["refresh_tokens"].create_index([("token_hash", ASCENDING)], unique=True)

        db["clinics"].create_index([("registration_code", ASCENDING)], unique=True)
        db["clinic_settings"].create_index([("clinic_id", ASCENDING)], unique=True)
        db["clinic_staff"].create_index([("user_id", ASCENDING)])

        db["doctors"].create_index([("user_id", ASCENDING)], unique=True)
        db["doctors"].create_index([("registration_number", ASCENDING)], unique=True)
        db["doctor_clinic_associations"].create_index([("clinic_id", ASCENDING), ("doctor_id", ASCENDING)])

        db["patient_identities"].create_index([("global_patient_id", ASCENDING)], unique=True)
        db["patient_identities"].create_index([("phone_number", ASCENDING)], unique=True)
        db["patient_clinic_profiles"].create_index(
            [("clinic_id", ASCENDING), ("clinic_patient_id", ASCENDING)], unique=True
        )
        db["patient_clinic_profiles"].create_index(
            [("clinic_id", ASCENDING), ("patient_identity_id", ASCENDING)], unique=True
        )

        db["appointments"].create_index([("appointment_number", ASCENDING)], unique=True)
        db["appointments"].create_index([("clinic_id", ASCENDING), ("appointment_date", ASCENDING)])
        db["patient_queue"].create_index([("appointment_id", ASCENDING)], unique=True)
        db["patient_queue"].create_index([("clinic_id", ASCENDING), ("queue_date", ASCENDING)])

        db["icd10_codes"].create_index([("code", ASCENDING)], unique=True)
        db["consultations"].create_index([("appointment_id", ASCENDING)], unique=True)
        db["prescriptions"].create_index([("prescription_number", ASCENDING)], unique=True)
        db["prescriptions"].create_index([("consultation_id", ASCENDING)], unique=True)
        db["patient_medical_records"].create_index(
            [("patient_identity_id", ASCENDING), ("source_clinic_id", ASCENDING), ("record_date", DESCENDING)]
        )

        db["invoices"].create_index([("invoice_number", ASCENDING)], unique=True)
        db["invoices"].create_index([("clinic_id", ASCENDING)])
        db["payments"].create_index([("receipt_number", ASCENDING)], unique=True)
        db["payments"].create_index([("invoice_id", ASCENDING)])

        db["patient_consents"].create_index([("consent_token", ASCENDING)], unique=True)
        db["patient_consents"].create_index([("patient_identity_id", ASCENDING)])

        db["laboratories"].create_index([("code", ASCENDING)], unique=True)
        db["laboratory_orders"].create_index([("order_number", ASCENDING)], unique=True)
        db["platform_settings"].create_index([("key", ASCENDING)], unique=True)
        _indexes_created = True
    except Exception:
        # Defer marking created if connection is temporarily unavailable
        pass


def get_db() -> Generator[Database, None, None]:
    yield get_database()
