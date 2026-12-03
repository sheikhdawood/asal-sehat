from datetime import datetime, date, time, timedelta
from pymongo.errors import DuplicateKeyError
from app.database import get_database, utc_now
from app.models import (
    User, Role, UserRole,
    Clinic, ClinicBranch, ClinicStaff, ClinicSubscription, ClinicSettings, ClinicService,
    Doctor, DoctorQualification, DoctorClinicAssociation,
    PatientIdentity, PatientClinicProfile,
    Appointment, PatientQueue,
    ICD10Code, Consultation, Diagnosis, Prescription, PrescriptionItem,
    Invoice, InvoiceItem, Payment,
    Laboratory, LaboratoryTest,
    PatientMedicalRecord, PlatformSetting
)
from app.core.security import get_password_hash
from app.core.permissions import ROLE_PERMISSIONS
from app.core.pdf_generator import generate_prescription_pdf
from app.core.storage import storage_service


def _insert(db, model):
    db[model.COLLECTION_NAME].insert_one(model.to_mongo())
    return model


def _insert_many(db, models):
    if not models:
        return
    coll = db[models[0].COLLECTION_NAME]
    coll.insert_many([m.to_mongo() for m in models])


def seed_database():
    db = get_database()

    # Fast check if already seeded
    if db[Clinic.COLLECTION_NAME].find_one():
        return

    # Acquire atomic lock document so concurrent serverless cold starts do not race
    lock_id = "__seed_lock__"
    try:
        db[PlatformSetting.COLLECTION_NAME].insert_one({
            "_id": lock_id,
            "id": lock_id,
            "key": lock_id,
            "value": "in_progress",
            "category": "system",
            "updated_at": utc_now(),
        })
    except DuplicateKeyError:
        import time as _time
        for _ in range(50):
            lock_doc = db[PlatformSetting.COLLECTION_NAME].find_one({"_id": lock_id})
            if not lock_doc or lock_doc.get("value") == "completed":
                return
            _time.sleep(0.1)
        return

    try:
        if db[Clinic.COLLECTION_NAME].find_one():
            return

        print("--- SEEDING ASAL SEHAT HEALTHCARE ECOSYSTEM (MONGODB - SRINAGAR, J&K) ---")

        # 1. ROLES
        roles_dict = {}
        for r_name, perms in ROLE_PERMISSIONS.items():
            role = Role(
                name=r_name,
                display_name=r_name,
                description=f"{r_name} role for platform or clinic context",
                scope="platform" if r_name == "Super Admin" else "clinic",
                permissions=",".join(perms)
            )
            _insert(db, role)
            roles_dict[r_name] = role

        # 2. ICD-10 CODES
        icd_data = [
            ("I10", "Essential (primary) hypertension", "Circulatory"),
            ("E11.9", "Type 2 diabetes mellitus without complications", "Endocrine"),
            ("J06.9", "Acute upper respiratory infection, unspecified", "Respiratory"),
            ("M54.5", "Low back pain", "Musculoskeletal"),
            ("K29.7", "Gastritis, unspecified", "Digestive"),
            ("E78.5", "Hyperlipidemia, unspecified", "Metabolic"),
            ("J45.909", "Unspecified asthma, uncomplicated", "Respiratory")
        ]
        _insert_many(db, [
            ICD10Code(code=code, description=desc, category=cat, is_common=True)
            for code, desc, cat in icd_data
        ])

        # 3. CLINICS IN SRINAGAR
        clinic_a = _insert(db, Clinic(
            name="Kashmir Health Oasis Clinic",
            registration_code="KHO",
            email="care@kashmirhealthoasis.com",
            phone_number="0194-2456789",
            address="Opposite Govt Medical College, Karan Nagar",
            city="Srinagar",
            state="Jammu & Kashmir",
            postal_code="190010",
            is_active=True,
            is_verified=True
        ))

        _insert(db, ClinicSettings(
            clinic_id=clinic_a.id,
            patient_id_prefix="KHO-",
            invoice_number_prefix="INV-KHO-",
            current_patient_counter=105,
            current_invoice_counter=103,
            sms_notifications_enabled=True,
            consultation_buffer_minutes=15,
            gstin="01AABCK1234F1Z5"
        ))

        _insert(db, ClinicBranch(
            clinic_id=clinic_a.id,
            name="Main Branch - Karan Nagar",
            phone_number="0194-2456789",
            address="Karan Nagar, Srinagar",
            is_main=True,
            is_active=True
        ))

        _insert(db, ClinicSubscription(
            clinic_id=clinic_a.id,
            plan_tier="Premium",
            monthly_price=3499.00,
            status="active",
            starts_at=datetime.utcnow() - timedelta(days=10),
            renews_at=datetime.utcnow() + timedelta(days=20)
        ))

        _insert_many(db, [
            ClinicService(clinic_id=clinic_a.id, name="Cardiology Consultation", category="Consultation", price=600.0, tax_rate_percent=0.0),
            ClinicService(clinic_id=clinic_a.id, name="12-Lead ECG", category="Diagnostic", price=350.0, tax_rate_percent=0.0),
            ClinicService(clinic_id=clinic_a.id, name="Echocardiography (2D Echo)", category="Diagnostic", price=1800.0, tax_rate_percent=0.0),
        ])

        clinic_b = _insert(db, Clinic(
            name="Dalview Medical Care",
            registration_code="DMC",
            email="info@dalviewcare.in",
            phone_number="0194-2501234",
            address="Boulevard Road, Dalgate",
            city="Srinagar",
            state="Jammu & Kashmir",
            postal_code="190001",
            is_active=True,
            is_verified=True
        ))

        _insert(db, ClinicSettings(
            clinic_id=clinic_b.id,
            patient_id_prefix="DMC-",
            invoice_number_prefix="INV-DMC-",
            current_patient_counter=203,
            current_invoice_counter=201,
            sms_notifications_enabled=True
        ))

        _insert(db, ClinicSubscription(
            clinic_id=clinic_b.id,
            plan_tier="Growth",
            monthly_price=1999.00,
            status="active",
            starts_at=datetime.utcnow() - timedelta(days=5),
            renews_at=datetime.utcnow() + timedelta(days=25)
        ))

        # 4. USERS & ROLES
        admin_user = _insert(db, User(
            phone_number="9419000000",
            email="admin@asalsehat.in",
            hashed_password=get_password_hash("Admin@123"),
            full_name="Platform Super Admin",
            user_type="platform_admin",
            is_active=True,
            is_verified=True
        ))
        _insert(db, UserRole(user_id=admin_user.id, role_id=roles_dict["Super Admin"].id))

        doc1_user = _insert(db, User(
            phone_number="9419011223",
            email="dr.farooq@kashmirhealthoasis.com",
            hashed_password=get_password_hash("Doctor@123"),
            full_name="Dr. Farooq Ahmad Lone",
            user_type="doctor",
            is_active=True,
            is_verified=True
        ))
        _insert(db, UserRole(user_id=doc1_user.id, role_id=roles_dict["Doctor"].id, clinic_id=clinic_a.id))

        doctor1 = _insert(db, Doctor(
            user_id=doc1_user.id,
            registration_number="JKMC-2012-4589",
            council_name="Jammu & Kashmir Medical Council",
            specialty="Consultant Cardiologist",
            experience_years=14,
            bio="Former Associate Professor GMC Srinagar. Senior Cardiologist specializing in preventive cardiology and hypertension.",
            is_verified=True
        ))

        _insert_many(db, [
            DoctorQualification(doctor_id=doctor1.id, degree="MBBS", institution="Government Medical College, Srinagar", year_completed=2008),
            DoctorQualification(doctor_id=doctor1.id, degree="MD Medicine", institution="SKIMS Soura, Srinagar", year_completed=2012),
        ])
        _insert(db, DoctorClinicAssociation(doctor_id=doctor1.id, clinic_id=clinic_a.id, consultation_fee=600.0, follow_up_fee=300.0, is_primary=True))

        doc2_user = _insert(db, User(
            phone_number="9419033445",
            email="dr.mehreen@dalviewcare.in",
            hashed_password=get_password_hash("Doctor@123"),
            full_name="Dr. Mehreen Qadir",
            user_type="doctor",
            is_active=True,
            is_verified=True
        ))
        _insert(db, UserRole(user_id=doc2_user.id, role_id=roles_dict["Doctor"].id, clinic_id=clinic_b.id))

        doctor2 = _insert(db, Doctor(
            user_id=doc2_user.id,
            registration_number="JKMC-2016-7812",
            council_name="Jammu & Kashmir Medical Council",
            specialty="Consultant Physician & Diabetologist",
            experience_years=9,
            bio="Specialist in Metabolic Health, Diabetes Management and Geriatric Medicine.",
            is_verified=True
        ))
        _insert(db, DoctorClinicAssociation(doctor_id=doctor2.id, clinic_id=clinic_b.id, consultation_fee=500.0, follow_up_fee=300.0, is_primary=True))

        rec_user = _insert(db, User(
            phone_number="9419022334",
            email="reception@kashmirhealthoasis.com",
            hashed_password=get_password_hash("Staff@123"),
            full_name="Aasia Jan",
            user_type="clinic_staff",
            is_active=True,
            is_verified=True
        ))
        _insert(db, UserRole(user_id=rec_user.id, role_id=roles_dict["Receptionist"].id, clinic_id=clinic_a.id))
        _insert(db, ClinicStaff(user_id=rec_user.id, clinic_id=clinic_a.id, role_title="Receptionist"))

        # 5. DIAGNOSTIC LABORATORY
        lab = _insert(db, Laboratory(
            name="Valley PathLabs & Diagnostic Center",
            code="LAB-VPL-SXR",
            address="Main Market, Rajbagh, Srinagar",
            phone_number="0194-2311456",
            email="results@valleypathlabs.com",
            license_number="J&K-LAB-4412",
            is_verified=True,
            integration_mode="MANUAL_FALLBACK"
        ))

        _insert_many(db, [
            LaboratoryTest(laboratory_id=lab.id, test_code="LIPID-01", test_name="Lipid Profile Comprehensive", category="Biochemistry", sample_type="Blood (Serum)", turnaround_hours=12, price=650.0),
            LaboratoryTest(laboratory_id=lab.id, test_code="HBA1C", test_name="HbA1c Glycated Hemoglobin", category="Biochemistry", sample_type="Blood (EDTA)", turnaround_hours=6, price=450.0),
            LaboratoryTest(laboratory_id=lab.id, test_code="CBC", test_name="Complete Blood Count (CBC) with ESR", category="Pathology", sample_type="Whole Blood", turnaround_hours=4, price=300.0),
        ])

        # 6. PATIENTS & CROSS-CLINIC CASE STUDY
        pt1_user = _insert(db, User(
            phone_number="9419099887",
            hashed_password=get_password_hash("Patient@123"),
            full_name="Ghulam Hassan Dar",
            user_type="patient",
            is_active=True,
            is_verified=True
        ))
        _insert(db, UserRole(user_id=pt1_user.id, role_id=roles_dict["Patient"].id))

        pt1_ident = _insert(db, PatientIdentity(
            user_id=pt1_user.id,
            global_patient_id="AS-PAT-000101",
            full_name="Ghulam Hassan Dar",
            phone_number="9419099887",
            email="ghulam.dar@gmail.com",
            date_of_birth=date(1968, 5, 14),
            gender="Male",
            blood_group="B+",
            address="House #42, Lane 3, Lal Bazar",
            city="Srinagar",
            state="Jammu & Kashmir",
            emergency_contact_name="Bashir Ahmad Dar (Son)",
            emergency_contact_phone="9419099888"
        ))

        prof_a = _insert(db, PatientClinicProfile(
            clinic_id=clinic_a.id,
            patient_identity_id=pt1_ident.id,
            clinic_patient_id="KHO-00101",
            file_number="FILE-0101",
            outstanding_balance=0,
            registered_at=datetime.utcnow() - timedelta(days=2)
        ))

        apt1 = _insert(db, Appointment(
            appointment_number="APT-20261118-0001",
            clinic_id=clinic_a.id,
            patient_identity_id=pt1_ident.id,
            clinic_profile_id=prof_a.id,
            doctor_id=doctor1.id,
            appointment_date=date.today(),
            scheduled_start_time=time(10, 30),
            appointment_type="Scheduled",
            status="Completed",
            chief_complaint="High blood pressure readings, occasional morning headache",
            consultation_fee=600.0,
            is_paid=True
        ))

        consult1 = _insert(db, Consultation(
            appointment_id=apt1.id,
            clinic_id=clinic_a.id,
            doctor_id=doctor1.id,
            patient_identity_id=pt1_ident.id,
            symptoms="Frequent headache and fatigue. Home BP recorded at 155/95 mmHg.",
            clinical_observations="CVS: S1 S2 heard, no murmur. Chest: Clear. P/A: Soft.",
            systolic_bp=150,
            diastolic_bp=94,
            pulse_rate=78,
            temperature_f=98.4,
            weight_kg=74.5,
            random_blood_sugar=122,
            follow_up_date=date.today() + timedelta(days=14),
            follow_up_instructions="Check BP daily morning and evening. Report immediately if systolic > 170.",
            is_completed=True
        ))

        _insert(db, Diagnosis(
            consultation_id=consult1.id,
            icd10_code="I10",
            diagnosis_name="Essential (primary) hypertension",
            diagnosis_type="Primary"
        ))

        pdf_bytes = generate_prescription_pdf(
            clinic_name=clinic_a.name,
            clinic_address=clinic_a.address,
            clinic_phone=clinic_a.phone_number,
            doctor_name="Dr. Farooq Ahmad Lone",
            doctor_qualification="MBBS, MD Medicine",
            doctor_reg_no="JKMC-2012-4589",
            doctor_specialty="Consultant Cardiologist",
            patient_name=pt1_ident.full_name,
            patient_gender="Male",
            patient_age="58",
            clinic_patient_id="KHO-00101",
            prescription_number="RX-KHO-2026-000101",
            date_str=date.today().strftime("%d %b %Y"),
            vitals={"bp": "150/94 mmHg", "pulse": "78 bpm", "weight": "74.5 kg"},
            diagnoses=[{"name": "Essential hypertension", "code": "I10"}],
            medications=[
                {"name": "Telmisartan 40mg", "dosage": "1 Tab", "frequency": "Once daily", "duration": "14 Days", "instructions": "Morning after breakfast"},
                {"name": "Amlodipine 5mg", "dosage": "1 Tab", "frequency": "Once daily", "duration": "14 Days", "instructions": "Night at bedtime"}
            ],
            advice="Low sodium DASH diet. Daily brisk walking.",
            follow_up=(date.today() + timedelta(days=14)).strftime("%d %b %Y")
        )
        pdf_path = storage_service.save_file(pdf_bytes, "prescriptions", "RX-KHO-2026-000101.pdf")

        rx1 = _insert(db, Prescription(
            prescription_number="RX-KHO-2026-000101",
            consultation_id=consult1.id,
            clinic_id=clinic_a.id,
            doctor_id=doctor1.id,
            patient_identity_id=pt1_ident.id,
            status="finalised",
            pdf_url=pdf_path,
            general_advice="Low sodium DASH diet. 30 minutes brisk walking daily. Avoid pickles and excess salt.",
            diet_lifestyle_advice="Salt restricted diet (< 5g per day).",
            doctor_signature="DIGITALLY_SIGNED_DR_FAROOQ_LONE",
            finalised_at=datetime.utcnow() - timedelta(hours=2)
        ))

        _insert_many(db, [
            PrescriptionItem(
                prescription_id=rx1.id,
                medicine_name="Telmisartan 40mg",
                dosage="1 Tablet",
                frequency="Once daily",
                duration="14 Days",
                route="Oral",
                instructions="Morning after breakfast",
                total_quantity="14 Tablets"
            ),
            PrescriptionItem(
                prescription_id=rx1.id,
                medicine_name="Amlodipine 5mg",
                dosage="1 Tablet",
                frequency="Once daily",
                duration="14 Days",
                route="Oral",
                instructions="Night at bedtime",
                total_quantity="14 Tablets"
            ),
        ])

        _insert(db, PatientMedicalRecord(
            patient_identity_id=pt1_ident.id,
            source_clinic_id=clinic_a.id,
            consultation_id=consult1.id,
            record_type="Prescription",
            summary="Cardiology Consultation: Essential hypertension managed with Telmisartan + Amlodipine.",
            author_doctor_name="Dr. Farooq Ahmad Lone",
            record_date=datetime.utcnow() - timedelta(hours=2)
        ))

        inv1 = _insert(db, Invoice(
            invoice_number="KHO/2026/000101",
            clinic_id=clinic_a.id,
            patient_identity_id=pt1_ident.id,
            clinic_profile_id=prof_a.id,
            appointment_id=apt1.id,
            subtotal=600.0,
            discount_amount=0.0,
            tax_amount=0.0,
            total_amount=600.0,
            paid_amount=600.0,
            balance_amount=0.0,
            payment_status="Paid",
            notes="Full consultation charge received"
        ))

        _insert(db, InvoiceItem(
            invoice_id=inv1.id,
            item_type="Consultation",
            description="Specialist Cardiology Consultation",
            unit_price=600.0,
            quantity=1,
            total_price=600.0
        ))

        _insert(db, Payment(
            receipt_number="RCP-KHO-2026-000101",
            invoice_id=inv1.id,
            clinic_id=clinic_a.id,
            amount=600.0,
            payment_method="UPI",
            transaction_reference="UPI/2026/9419099887",
            collected_by_user_id=rec_user.id,
            notes="Paid via UPI at reception",
            payment_date=datetime.utcnow()
        ))

        # 7. Patient 2: Saima Bano (Checked in today, in queue)
        pt2_user = _insert(db, User(
            phone_number="9906123456",
            hashed_password=get_password_hash("Patient@123"),
            full_name="Saima Bano",
            user_type="patient",
            is_active=True,
            is_verified=True
        ))
        _insert(db, UserRole(user_id=pt2_user.id, role_id=roles_dict["Patient"].id))

        pt2_ident = _insert(db, PatientIdentity(
            user_id=pt2_user.id,
            global_patient_id="AS-PAT-000102",
            full_name="Saima Bano",
            phone_number="9906123456",
            date_of_birth=date(1992, 8, 22),
            gender="Female",
            city="Srinagar"
        ))

        prof2_a = _insert(db, PatientClinicProfile(
            clinic_id=clinic_a.id,
            patient_identity_id=pt2_ident.id,
            clinic_patient_id="KHO-00102",
            file_number="FILE-0102",
            outstanding_balance=0
        ))

        apt2 = _insert(db, Appointment(
            appointment_number="APT-20261118-0002",
            clinic_id=clinic_a.id,
            patient_identity_id=pt2_ident.id,
            clinic_profile_id=prof2_a.id,
            doctor_id=doctor1.id,
            appointment_date=date.today(),
            scheduled_start_time=time(11, 0),
            appointment_type="Walk-in",
            status="Waiting",
            chief_complaint="Chest palpitations and anxiety after mild exertion",
            consultation_fee=600.0,
            is_paid=False
        ))

        _insert(db, PatientQueue(
            clinic_id=clinic_a.id,
            doctor_id=doctor1.id,
            appointment_id=apt2.id,
            token_number=2,
            queue_date=date.today(),
            status="Waiting"
        ))

        db[PlatformSetting.COLLECTION_NAME].update_one(
            {"_id": lock_id},
            {"$set": {"value": "completed", "updated_at": utc_now()}}
        )
        print("--- SEED DATA COMPLETED SUCCESSFULLY ---")
    except Exception as e:
        try:
            db[PlatformSetting.COLLECTION_NAME].delete_one({"_id": lock_id})
        except Exception:
            pass
        print(f"Error seeding database: {e}")
        raise
