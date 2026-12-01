import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Integer, Text, Numeric, Float
from sqlalchemy.orm import relationship
from app.database import Base

class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    invoice_number = Column(String(50), unique=True, index=True, nullable=False) # e.g. "KHO/2026/000125"
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), index=True, nullable=False)
    patient_identity_id = Column(String(36), ForeignKey("patient_identities.id", ondelete="CASCADE"), index=True, nullable=False)
    clinic_profile_id = Column(String(36), ForeignKey("patient_clinic_profiles.id", ondelete="CASCADE"), nullable=False)
    appointment_id = Column(String(36), ForeignKey("appointments.id", ondelete="SET NULL"), nullable=True)
    
    subtotal = Column(Numeric(10, 2), default=0.0, nullable=False)
    discount_amount = Column(Numeric(10, 2), default=0.0, nullable=False)
    tax_amount = Column(Numeric(10, 2), default=0.0, nullable=False)
    total_amount = Column(Numeric(10, 2), default=0.0, nullable=False)
    paid_amount = Column(Numeric(10, 2), default=0.0, nullable=False)
    balance_amount = Column(Numeric(10, 2), default=0.0, nullable=False)
    
    # Status: 'Unpaid', 'Partially Paid', 'Paid', 'Refunded', 'Cancelled'
    payment_status = Column(String(50), default="Unpaid", index=True, nullable=False)
    due_date = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    clinic = relationship("Clinic", back_populates="invoices")
    appointment = relationship("Appointment", back_populates="invoices")
    items = relationship("InvoiceItem", back_populates="invoice", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="invoice", cascade="all, delete-orphan")
    refunds = relationship("Refund", back_populates="invoice", cascade="all, delete-orphan")

class InvoiceItem(Base):
    __tablename__ = "invoice_items"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    invoice_id = Column(String(36), ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False)
    item_type = Column(String(50), default="Consultation", nullable=False) # 'Consultation', 'Procedure', 'Service', 'Lab'
    description = Column(String(255), nullable=False)
    sac_code = Column(String(20), default="999312", nullable=True) # Healthcare services SAC
    unit_price = Column(Numeric(10, 2), nullable=False)
    quantity = Column(Integer, default=1, nullable=False)
    discount_amount = Column(Numeric(10, 2), default=0.0, nullable=False)
    tax_rate_percent = Column(Float, default=0.0, nullable=False)
    tax_amount = Column(Numeric(10, 2), default=0.0, nullable=False)
    total_price = Column(Numeric(10, 2), nullable=False)

    invoice = relationship("Invoice", back_populates="items")

class Payment(Base):
    __tablename__ = "payments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    receipt_number = Column(String(50), unique=True, index=True, nullable=False) # e.g. "RCP-KHO-2026-000101"
    invoice_id = Column(String(36), ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    payment_method = Column(String(50), default="Cash", nullable=False) # 'Cash', 'UPI', 'Card', 'Bank Transfer'
    transaction_reference = Column(String(100), nullable=True) # UPI UTR or Card auth code
    collected_by_user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    notes = Column(Text, nullable=True)
    payment_date = Column(DateTime, default=datetime.utcnow, nullable=False)

    invoice = relationship("Invoice", back_populates="payments")

class Refund(Base):
    __tablename__ = "refunds"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    invoice_id = Column(String(36), ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False)
    payment_id = Column(String(36), ForeignKey("payments.id", ondelete="SET NULL"), nullable=True)
    amount = Column(Numeric(10, 2), nullable=False)
    reason = Column(Text, nullable=False)
    processed_by_user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    processed_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    invoice = relationship("Invoice", back_populates="refunds")

class TaxConfiguration(Base):
    __tablename__ = "tax_configurations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    clinic_id = Column(String(36), ForeignKey("clinics.id", ondelete="CASCADE"), nullable=False)
    service_type = Column(String(100), nullable=False) # e.g. 'Standard Medical Consultation', 'Cosmetic Procedure'
    gst_rate_percent = Column(Float, default=0.0, nullable=False) # 0% for clinical healthcare
    sac_code = Column(String(20), default="999312", nullable=False)
    description = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

