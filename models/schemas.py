from pydantic import BaseModel
from typing import Optional
from enum import Enum


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class Recommendation(str, Enum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    MANUAL_REVIEW = "MANUAL_REVIEW"


class InvoiceItem(BaseModel):
    material: str
    quantity: str
    unit_price: float
    total: float
    vendor_name: str
    gst_number: Optional[str] = None
    invoice_date: Optional[str] = None


class VendorVerification(BaseModel):
    vendor_name: str
    gst_valid: bool
    active_business: bool
    address_match: bool
    risk_score: int  # 0-100


class BankTransaction(BaseModel):
    date: str
    description: str
    amount: float
    category: str  # vendor_payment, cash_withdrawal, transfer


class ConstructionProgress(BaseModel):
    claimed_stage: str
    verified_stage: str
    match: bool
    confidence: float


class LoanVerificationResult(BaseModel):
    loan_id: str
    customer: str
    requested_amount: float
    invoice_verification: str  # Passed/Failed/Partial
    vendor_verification: str
    construction_progress: str  # percentage
    bank_usage_verification: str
    fraud_risk_score: int  # 0-100
    risk_level: RiskLevel
    recommendation: Recommendation
    flags: list[str] = []
    details: dict = {}
