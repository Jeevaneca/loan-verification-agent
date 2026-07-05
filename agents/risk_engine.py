"""Risk Scoring Engine — orchestrates all agents and produces final verdict."""
from models.schemas import LoanVerificationResult, RiskLevel, Recommendation
from core import WEIGHTS, LOW_RISK_MAX, MEDIUM_RISK_MAX


def calculate_risk_score(agent_results: dict) -> int:
    """Weighted risk score from all agent outputs."""
    doc_score = agent_results.get("document", {}).get("validation_score", 50)
    vendor_score = 100 - agent_results.get("vendor", {}).get("overall_score", 50)
    site_score = agent_results.get("construction", {}).get("risk_score", 50)
    bank_score = agent_results.get("bank", {}).get("risk_score", 50)
    fraud_score = agent_results.get("fraud", {}).get("risk_score", 50)

    # Invert doc/vendor scores (higher = better in their output, but we want risk)
    doc_risk = 100 - doc_score
    vendor_risk = vendor_score

    weighted = (
        doc_risk * WEIGHTS["document_validation"]
        + vendor_risk * WEIGHTS["vendor_verification"]
        + site_score * WEIGHTS["site_verification"]
        + bank_score * WEIGHTS["bank_transactions"]
        + fraud_score * WEIGHTS["fraud_signals"]
    )
    return min(int(weighted), 100)


def get_recommendation(risk_score: int, flags: list[str]) -> Recommendation:
    """Determine recommendation based on risk score and flags."""
    critical_flags = [f for f in flags if any(kw in f.lower() for kw in ["duplicate", "multiple loans", "fake", "inflated"])]
    if critical_flags:
        return Recommendation.REJECT
    if risk_score <= LOW_RISK_MAX:
        return Recommendation.APPROVE
    if risk_score <= MEDIUM_RISK_MAX:
        return Recommendation.MANUAL_REVIEW
    return Recommendation.REJECT


def run_verification(application: dict) -> LoanVerificationResult:
    """Main orchestrator: runs all agents and produces final result."""
    from agents.document_agent import verify_documents
    from agents.vendor_agent import verify_all_vendors
    from agents.construction_agent import verify_construction_progress
    from agents.bank_agent import categorize_transactions, analyze_fund_usage
    from agents.fraud_agent import detect_fraud_signals

    # Run all agents
    doc_result = verify_documents(application.get("documents", []))
    vendor_result = verify_all_vendors(doc_result.get("invoices", []))
    construction_result = verify_construction_progress(
        application.get("claimed_stage", "foundation"),
        application.get("site_images", []),
    )
    bank_txns = categorize_transactions(application.get("bank_transactions", []))
    bank_result = analyze_fund_usage(application.get("loan_amount", 0), bank_txns)
    fraud_result = detect_fraud_signals(application)

    # Aggregate results
    agent_results = {
        "document": doc_result,
        "vendor": vendor_result,
        "construction": construction_result,
        "bank": bank_result,
        "fraud": fraud_result,
    }

    # Calculate final score
    risk_score = calculate_risk_score(agent_results)
    all_flags = (
        doc_result.get("flags", [])
        + vendor_result.get("flags", [])
        + construction_result.get("flags", [])
        + bank_result.get("flags", [])
        + fraud_result.get("flags", [])
    )

    risk_level = RiskLevel.LOW if risk_score <= LOW_RISK_MAX else RiskLevel.MEDIUM if risk_score <= MEDIUM_RISK_MAX else RiskLevel.HIGH
    recommendation = get_recommendation(risk_score, all_flags)

    return LoanVerificationResult(
        loan_id=application.get("loan_id", ""),
        customer=application.get("customer_name", ""),
        requested_amount=application.get("loan_amount", 0),
        invoice_verification="Passed" if doc_result.get("validation_score", 0) > 60 else "Failed",
        vendor_verification="Passed" if vendor_result.get("overall_score", 0) > 60 else "Failed",
        construction_progress=f"{construction_result.get('verified_percentage', 0)}%",
        bank_usage_verification=bank_result.get("verdict", "Review"),
        fraud_risk_score=risk_score,
        risk_level=risk_level,
        recommendation=recommendation,
        flags=all_flags,
        details=agent_results,
    )
