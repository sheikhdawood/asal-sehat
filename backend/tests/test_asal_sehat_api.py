import os
import random

# Default to in-memory mongomock for isolated, fast unit/integration tests
os.environ.setdefault("MONGODB_URI", "mongomock://localhost/asalsehat_test")
os.environ.setdefault("MONGODB_DB_NAME", "asalsehat_test")

from fastapi.testclient import TestClient
from app.main import app
from app.database import get_database
from app.seed_data import seed_database
from app.models import (
    Clinic, PatientIdentity, PatientClinicProfile, Prescription
)

seed_database()
client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert "ASAL SEHAT" in response.json()["system"]


def test_login_and_auth():
    # Test Clinic Doctor Login
    response = client.post("/api/v1/auth/login", json={
        "phone_number": "9419011223",
        "password": "Doctor@123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "Doctor" in data["roles"]

    # Test Super Admin Login
    admin_resp = client.post("/api/v1/auth/login", json={
        "phone_number": "9419000000",
        "password": "Admin@123"
    })
    assert admin_resp.status_code == 200
    assert "Super Admin" in admin_resp.json()["roles"]


def test_patient_registration_workflow():
    test_phone = f"9419{random.randint(100000, 999999)}"

    # Receptionist logs in
    rec_login = client.post("/api/v1/auth/login", json={
        "phone_number": "9419022334",
        "password": "Staff@123"
    })
    rec_token = rec_login.json()["access_token"]
    clinic_id = rec_login.json()["clinic_id"]

    headers = {
        "Authorization": f"Bearer {rec_token}",
        "x-clinic-id": clinic_id
    }

    # Step 1: Check phone number
    check_resp = client.get(f"/api/v1/patients/check-phone/{test_phone}", headers=headers)
    assert check_resp.status_code == 200
    assert check_resp.json()["exists_globally"] is False

    # Step 2: Register patient at Clinic A
    reg_payload = {
        "phone_number": test_phone,
        "full_name": "Tariq Ahmad Bhat",
        "gender": "Male",
        "city": "Srinagar",
        "address": "Nowhatta, Downtown Srinagar",
        "initial_complaint": "Persistent cough and mild fever",
        "auto_create_appointment": False
    }
    reg_resp = client.post("/api/v1/patients/register", json=reg_payload, headers=headers)
    assert reg_resp.status_code == 200
    reg_data = reg_resp.json()
    assert reg_data["success"] is True
    assert reg_data["global_patient_id"].startswith("AS-PAT-")
    assert reg_data["clinic_patient_id"].startswith("KHO-")
    assert reg_data["sms_status"] == "DELIVERED"

    # Step 3: Register same patient at Clinic B (Dalview Medical Care)
    db = get_database()
    clinic_b = db[Clinic.COLLECTION_NAME].find_one({"registration_code": "DMC"})
    clinic_b_id = clinic_b["id"]

    # Clinic B Doctor login (authorized in Clinic B)
    doc_b_login = client.post("/api/v1/auth/login", json={
        "phone_number": "9419033445",
        "password": "Doctor@123"
    })
    doc_b_token = doc_b_login.json()["access_token"]

    headers_b = {
        "Authorization": f"Bearer {doc_b_token}",
        "x-clinic-id": clinic_b_id
    }

    # Check phone at Clinic B: should show exists globally, but NOT in Clinic B!
    check_b = client.get(f"/api/v1/patients/check-phone/{test_phone}", headers=headers_b)
    assert check_b.status_code == 200
    assert check_b.json()["exists_globally"] is True
    assert check_b.json()["exists_in_clinic"] is False

    # Register at Clinic B: Receives separate clinic-specific ID (DMC-XXXXX)
    reg_b = client.post("/api/v1/patients/register", json=reg_payload, headers=headers_b)
    assert reg_b.status_code == 200
    assert reg_b.json()["clinic_patient_id"].startswith("DMC-")
    assert reg_b.json()["global_patient_id"] == reg_data["global_patient_id"]


def test_cross_clinic_privacy_and_consent_flow():
    """
    Mandatory Acceptance Scenario:
    1. Clinic A creates consultation/prescription.
    2. Clinic B cannot automatically see Clinic A's medical records.
    3. Clinic B requests consent.
    4. Patient approves consent.
    5. Clinic B accesses records and access is logged.
    6. Patient revokes consent.
    7. Future access is immediately blocked.
    """
    db = get_database()
    clinic_a = db[Clinic.COLLECTION_NAME].find_one({"registration_code": "KHO"})
    clinic_b = db[Clinic.COLLECTION_NAME].find_one({"registration_code": "DMC"})
    patient = db[PatientIdentity.COLLECTION_NAME].find_one({"phone_number": "9419099887"})

    # Doctor 1 token (Clinic A)
    doc_login = client.post("/api/v1/auth/login", json={"phone_number": "9419011223", "password": "Doctor@123"})
    doc_token = doc_login.json()["access_token"]

    # Doctor 2 token (Clinic B)
    doc2_login = client.post("/api/v1/auth/login", json={"phone_number": "9419033445", "password": "Doctor@123"})
    doc2_token = doc2_login.json()["access_token"]

    # Step 1: Clinic A views records (Allowed)
    headers_a = {"Authorization": f"Bearer {doc_token}", "x-clinic-id": clinic_a["id"]}
    rec_a = client.get(f"/api/v1/clinical/patient/{patient['id']}/records", headers=headers_a)
    assert rec_a.status_code == 200
    assert len(rec_a.json()) >= 1

    # Step 2: Clinic B attempts to view patient's records directly
    headers_b = {"Authorization": f"Bearer {doc2_token}", "x-clinic-id": clinic_b["id"]}
    rec_b = client.get(f"/api/v1/clinical/patient/{patient['id']}/records", headers=headers_b)
    assert rec_b.status_code == 200
    for r in rec_b.json():
        assert r["clinic_name"] != clinic_a["name"]

    # Step 3: Clinic B initiates a Cross-Clinic Consent Request
    consent_req_payload = {
        "patient_identity_id": patient["id"],
        "source_clinic_id": clinic_a["id"],
        "purpose_of_access": "Second opinion for persistent hypertension",
        "scope_type": "all_records",
        "expires_in_days": 30
    }
    req_resp = client.post("/api/v1/consents/requests", json=consent_req_payload, headers=headers_b)
    assert req_resp.status_code == 200
    consent_id = req_resp.json()["consent_id"]

    # Step 4: Patient logs in and approves consent
    pt_login = client.post("/api/v1/auth/verify-otp", json={"phone_number": "9419099887", "otp": "123456"})
    pt_token = pt_login.json()["access_token"]
    pt_headers = {"Authorization": f"Bearer {pt_token}"}

    approve_resp = client.post(f"/api/v1/consents/{consent_id}/approve", json={"scope_type": "all_records"}, headers=pt_headers)
    assert approve_resp.status_code == 200
    assert approve_resp.json()["status"] == "approved"

    # Step 5: Clinic B can now view shared records
    shared_resp = client.get(f"/api/v1/consents/shared-records/{consent_id}", headers=headers_b)
    assert shared_resp.status_code == 200
    shared_data = shared_resp.json()
    assert len(shared_data["records"]) >= 1
    assert shared_data["records"][0]["is_cross_clinic"] is True

    # Step 6: Patient revokes permission
    revoke_resp = client.post(f"/api/v1/consents/{consent_id}/revoke", headers=pt_headers)
    assert revoke_resp.status_code == 200
    assert revoke_resp.json()["status"] == "revoked"

    # Step 7: Clinic B tries to access again -> Must be 403 Forbidden!
    blocked_resp = client.get(f"/api/v1/consents/shared-records/{consent_id}", headers=headers_b)
    assert blocked_resp.status_code == 403
    assert "revoked" in blocked_resp.json()["detail"].lower()


def test_prescription_pdf_generation():
    db = get_database()
    rx = db[Prescription.COLLECTION_NAME].find_one()
    rx_id = rx["id"]

    pdf_resp = client.get(f"/api/v1/clinical/prescriptions/{rx_id}/pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")


def test_billing_and_payment():
    rec_login = client.post("/api/v1/auth/login", json={"phone_number": "9419022334", "password": "Staff@123"})
    rec_token = rec_login.json()["access_token"]
    clinic_id = rec_login.json()["clinic_id"]

    headers = {"Authorization": f"Bearer {rec_token}", "x-clinic-id": clinic_id}

    db = get_database()
    prof = db[PatientClinicProfile.COLLECTION_NAME].find_one({"clinic_id": clinic_id})

    inv_payload = {
        "patient_identity_id": prof["patient_identity_id"],
        "clinic_profile_id": prof["id"],
        "items": [
            {"item_type": "Consultation", "description": "General Follow-up", "unit_price": 500.0, "quantity": 1, "discount_amount": 50.0, "tax_rate_percent": 0.0},
            {"item_type": "Procedure", "description": "Wound Dressing", "unit_price": 200.0, "quantity": 1, "discount_amount": 0.0, "tax_rate_percent": 0.0}
        ],
        "auto_record_payment": True,
        "payment_method": "Cash"
    }

    inv_resp = client.post("/api/v1/billing/invoices", json=inv_payload, headers=headers)
    assert inv_resp.status_code == 200
    inv_data = inv_resp.json()
    assert inv_data["success"] is True
    assert inv_data["total_amount"] == 650.0
    assert inv_data["payment_status"] == "Paid"
    assert inv_data["payment"]["receipt_number"].startswith("RCP-KHO-")


def test_admin_create_users_all_roles():
    admin_login = client.post("/api/v1/auth/login", json={"phone_number": "9419000000", "password": "Admin@123"})
    admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}

    db = get_database()
    clinic = db[Clinic.COLLECTION_NAME].find_one({"registration_code": "KHO"})

    # Non-super-admin cannot create users
    doc_login = client.post("/api/v1/auth/login", json={"phone_number": "9419011223", "password": "Doctor@123"})
    forbidden_resp = client.post(
        "/api/v1/admin/users",
        json={"phone_number": "9419888000", "password": "Test@123", "full_name": "Nope", "role": "Patient"},
        headers={"Authorization": f"Bearer {doc_login.json()['access_token']}"}
    )
    assert forbidden_resp.status_code == 403

    suffix = random.randint(1000, 9999)
    cases = [
        {"phone": f"941911{suffix}", "role": "Super Admin", "clinic_id": None},
        {"phone": f"941922{suffix}", "role": "Doctor", "clinic_id": clinic["id"]},
        {"phone": f"941933{suffix}", "role": "Receptionist", "clinic_id": clinic["id"]},
        {"phone": f"941944{suffix}", "role": "Patient", "clinic_id": None},
    ]

    for c in cases:
        payload = {
            "phone_number": c["phone"],
            "password": "Password@123",
            "full_name": f"Test {c['role']}",
            "role": c["role"],
        }
        if c["clinic_id"]:
            payload["clinic_id"] = c["clinic_id"]

        resp = client.post("/api/v1/admin/users", json=payload, headers=admin_headers)
        assert resp.status_code == 201
        assert resp.json()["role"] == c["role"]

        # Created user can log in immediately
        login_resp = client.post("/api/v1/auth/login", json={"phone_number": c["phone"], "password": "Password@123"})
        assert login_resp.status_code == 200
        assert c["role"] in login_resp.json()["roles"]

    list_resp = client.get("/api/v1/admin/users", headers=admin_headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()) >= 10
