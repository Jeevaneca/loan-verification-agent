"""Bank Transaction Analysis Agent — verifies loan fund usage."""
from models.schemas import BankTransaction


def categorize_transactions(transactions: list[dict]) -> list[BankTransaction]:
    """Categorize bank transactions into construction-related vs suspicious."""
    categorized = []
    construction_keywords = ["cement", "steel", "brick", "sand", "hardware", "construction", "building", "material"]
    
    for txn in transactions:
        desc = txn.get("description", "").lower()
        amount = txn.get("amount", 0)
        
        if any(kw in desc for kw in construction_keywords):
            category = "vendor_payment"
        elif "cash" in desc or "atm" in desc or "withdrawal" in desc:
            category = "cash_withdrawal"
        elif "transfer" in desc or "neft" in desc or "imps" in desc:
            category = "transfer"
        else:
            category = "other"
        
        categorized.append(BankTransaction(
            date=txn.get("date", ""),
            description=txn.get("description", ""),
            amount=amount,
            category=category,
        ))
    return categorized


def analyze_fund_usage(loan_amount: float, transactions: list[BankTransaction]) -> dict:
    """Analyze if loan funds were used for construction."""
    vendor_payments = sum(t.amount for t in transactions if t.category == "vendor_payment")
    cash_withdrawals = sum(t.amount for t in transactions if t.category == "cash_withdrawal")
    transfers = sum(t.amount for t in transactions if t.category == "transfer")
    other = sum(t.amount for t in transactions if t.category == "other")

    construction_ratio = vendor_payments / max(loan_amount, 1)
    cash_ratio = cash_withdrawals / max(loan_amount, 1)

    flags = []
    risk_score = 0

    # More than 50% as cash withdrawals = high risk
    if cash_ratio > 0.5:
        flags.append(f"High cash withdrawals: ₹{cash_withdrawals:,.0f} ({cash_ratio:.0%} of loan)")
        risk_score += 40

    # Less than 30% to construction vendors = suspicious
    if construction_ratio < 0.3:
        flags.append(f"Low vendor payments: only ₹{vendor_payments:,.0f} ({construction_ratio:.0%} of loan)")
        risk_score += 30

    # Large single cash withdrawals
    large_cash = [t for t in transactions if t.category == "cash_withdrawal" and t.amount > loan_amount * 0.2]
    if large_cash:
        flags.append(f"{len(large_cash)} large cash withdrawal(s) > 20% of loan amount")
        risk_score += 20

    return {
        "loan_amount": loan_amount,
        "vendor_payments": vendor_payments,
        "cash_withdrawals": cash_withdrawals,
        "transfers": transfers,
        "other_expenses": other,
        "construction_ratio": round(construction_ratio, 2),
        "cash_ratio": round(cash_ratio, 2),
        "risk_score": min(risk_score, 100),
        "flags": flags,
        "verdict": "Passed" if risk_score < 30 else "Failed" if risk_score > 60 else "Review",
    }
