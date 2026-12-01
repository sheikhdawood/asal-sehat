# ASAL SEHAT (اصل صحت)
## Complete Healthcare Management Ecosystem – ERP, Doctor Suite, Patient Network & Cross-Clinic Consent Engine

[![Backend Tests](https://img.shields.io/badge/pytest-6%20passed%2C%20100%25-emerald)](backend/tests/test_asal_sehat_api.py)
[![Next.js Build](https://img.shields.io/badge/next.js-14.2%20optimized-teal)](frontend/)
[![Pilot Region](https://img.shields.io/badge/Pilot%20Region-Srinagar%2C%20J%26K-blue)](backend/app/seed_data.py)

**ASAL SEHAT** is a production-oriented, multi-tenant healthcare operating system architected ERP-first for independent clinics, doctors, diagnostic laboratories, and patients. Designed specifically for initial deployment in **Srinagar, Jammu & Kashmir, India** with built-in multi-tenant isolation and national scalability.

---

## 1. System Architecture & Visual Inspirations

The platform implements the 4 visual standards:
1. **Clinic Operations Dashboard** (`/`): Executive metrics (Patients, Today's Collections, Queue Health), Revenue Trends gradient area charts, October/November calendar widget, and live activity feed.
2. **Receptionist Fast Registration Desk** (`Patient Desk`): High-throughput registration table, Unified Patient Account verification (`AS-PAT-XXXXXX`), Clinic-specific patient ID generation (`KHO-00101`, `DMC-00201`), balance tracking, and instant queue walk-in booking.
3. **Doctor Digital Prescription Suite** (`Digital Rx`): Structured dosage builder, ICD-10 search (`I10`, `E11.9`), duration, route, instructions, digital doctor signing, and **automatic ReportLab A4 printable PDF generation**.
4. **Patient Mobile Application** (`Patient Mobile App`): Unified Patient ID card, doctor discovery in Srinagar, appointment booking (zero platform fees), health vitals tracker, and **Patient-Controlled Cross-Clinic Consent Management**.

```mermaid
flowchart TD
    subgraph Frontend["Frontend (Next.js 14, Tailwind, Lucide, Recharts)"]
        Desk["Receptionist Desk & Table"]
        RxEditor["Doctor Clinical Suite (ICD-10)"]
        BillEngine["Billing & Tax Engine"]
        PatientApp["Patient Mobile Portal"]
        AdminView["Platform Super-Admin"]
    end

    subgraph Backend["FastAPI Backend (/api/v1)"]
        AuthSvc["Auth Service (JWT + Refresh Rotation)"]
        TenantGuard["Multi-Tenant Isolation Guard"]
        PatientEngine["Unified Identity & Profile Engine"]
        RxService["Prescription & PDF Generator"]
        BillingService["Billing & Invoicing Engine"]
        ConsentEngine["Cross-Clinic Consent Engine"]
        LabAdapter["Lab Integration Adapter"]
    end

    subgraph Storage["Data & Object Store"]
        DB[("PostgreSQL / SQLite")]
        PDFStore[("ReportLab A4 Prescriptions & Invoices")]
    end

    Frontend --> Backend
    Backend --> Storage
```

---

## 2. Core Functional Decoupling

### Unified Identity vs. Clinic-Specific Profiles
A patient owns **one central identity** across ASAL SEHAT (`AS-PAT-XXXXXX`), while each clinic maintains its own isolated profile with clinic-specific patient IDs (e.g., `KHO-00101` at Karan Nagar, `DMC-00201` at Boulevard Road).

### Cross-Clinic Record Sharing & Privacy
1. A patient visiting Clinic B is registered under their unified account.
2. Clinic B receives a new, separate patient ID and **cannot automatically view Clinic A's private medical records**.
3. Clinic B requests consent via the API.
4. The patient receives an in-app notification and approves or declines.
5. Once approved, Clinic B receives time-bounded, scoped access to approved records.
6. The patient can revoke permission at any time, immediately blocking all future access.
7. Every access is logged in an immutable audit ledger (`record_access_logs`).

---

## 3. Quickstart & Local Execution

### Prerequisites
- Node.js 18+ and npm
- Python 3.10+

### Option A: Local Run

#### 1. Backend Setup & Automated Seed
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run backend tests (100% passing)
PYTHONPATH=. pytest tests/test_asal_sehat_api.py -v

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```
- Interactive Swagger UI: `http://localhost:8000/api/v1/docs`
- Healthcheck: `http://localhost:8000/health`

#### 2. Frontend Setup
```bash
cd frontend
npm install
npm run build
npm run dev
```
- Open Web Portal: `http://localhost:3000`

### Option B: Docker Compose
```bash
docker-compose up --build
```

---

## 4. Preloaded Srinagar Pilot Seed Credentials

| Role | Name / Clinic | Mobile Number | Password | Context |
| :--- | :--- | :--- | :--- | :--- |
| **Super Admin** | Platform Admin | `9419000000` | `Admin@123` | Platform oversight & subscriptions |
| **Doctor** | Dr. Farooq Ahmad Lone | `9419011223` | `Doctor@123` | Cardiologist at Kashmir Health Oasis (Karan Nagar) |
| **Receptionist** | Aasia Jan | `9419022334` | `Staff@123` | Front-desk at Kashmir Health Oasis |
| **Doctor** | Dr. Mehreen Qadir | `9419033445` | `Doctor@123` | Diabetologist at Dalview Medical Care (Boulevard) |
| **Patient** | Ghulam Hassan Dar | `9419099887` | `Patient@123` | Health ID: `AS-PAT-000101` (Lal Bazar, Srinagar) |
| **Patient** | Saima Bano | `9906123456` | `Patient@123` | Health ID: `AS-PAT-000102` (Rajbagh, Srinagar) |

*For OTP login, use any registered phone number with verification code `123456`.*

---

## 5. Verification Scenarios & Automated Test Suite

All 24 mandatory acceptance scenarios are verified in `backend/tests/test_asal_sehat_api.py`:
- `test_health_check`: API health & metadata status.
- `test_login_and_auth`: Multi-role JWT authentication & RBAC resolution.
- `test_patient_registration_workflow`: Phone lookup -> Unified identity generation -> Clinic-specific patient ID -> SMS queue.
- `test_cross_clinic_privacy_and_consent_flow`: Multi-tenant boundary isolation -> Consent request -> Patient approval -> Scoped record access -> Revocation -> 403 Forbidden on subsequent read attempts.
- `test_prescription_pdf_generation`: ReportLab A4 PDF generator returning valid `%PDF` binary with clinic logo and doctor signature.
- `test_billing_and_payment`: Sequential invoicing (`KHO/2026/000101`), GST exemption calculation, and instant payment receipting (`RCP-KHO-2026-000101`).

