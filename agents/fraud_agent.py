"""Fraud Detection Agent — identifies red flags and anomalies."""
import hashlib


def check_duplicate_invoices(invoice_hash: str, database: list[dict]) -> bool:
    """Check if same invoice submitted in multiple applications."""
    return any(d.get("invoice_hash") == invoice_hash for d in database)


def hash_invoice(invoice_text: str) -> str:
    """Generate hash for invoice deduplication."""
    return hashlib.sha256(invoice_text.strip().lower().encode()).hexdigest()


def check_price_anomalies(invoices: list[dict], benchmarks: dict) -> list[str]:
    """Flag materials priced significantly above/below market rates."""
    flags = []
    for inv in invoices:
        material = inv.get("material", "").lower()
        unit_price = inv.get("unit_price", 0)
        if material in benchmarks:
            bm = benchmarks[material]
            if unit_price < bm["min_price"] * 0.5:
                flags.append(f"{material}: price ₹{unit_price} suspiciously low (market: ₹{bm['min_price']}-{bm['max_price']})")
            elif unit_price > bm["max_price"] * 2:
                flags.append(f"{material}: price ₹{unit_price} inflated (market: ₹{bm['min_price']}-{bm['max_price']})")
    return flags


def check_quantity_reasonableness(invoices: list[dict], loan_amount: float) -> list[str]:
    """Check if material quantities make sense for the loan amount."""
    flags = []
    total_invoice_value = sum(inv.get("total", 0) for inv in invoices)

    if total_invoice_value < loan_amount * 0.3:
        flags.append(f"Total invoice value (₹{total_invoice_value:,.0f}) is only {total_invoice_value/loan_amount:.0%} of loan (₹{loan_amount:,.0f})")

    if total_invoice_value > loan_amount * 1.5:
        flags.append(f"Invoice total (₹{total_invoice_value:,.0f}) exceeds loan amount by {total_invoice_value/loan_amount:.0%}")

    return flags


def detect_fraud_signals(application: dict, database: list[dict] = []) -> dict:
    """Run all fraud checks on a loan application."""
    flags = []
    risk_score = 0

    invoices = application.get("invoices", [])
    loan_amount = application.get("loan_amount", 0)
    from core import MATERIAL_BENCHMARKS

    # Price anomalies
    price_flags = check_price_anomalies(invoices, MATERIAL_BENCHMARKS)
    flags.extend(price_flags)
    risk_score += len(price_flags) * 15

    # Quantity reasonableness
    qty_flags = check_quantity_reasonableness(invoices, loan_amount)
    flags.extend(qty_flags)
    risk_score += len(qty_flags) * 20

    # Duplicate invoices
    for inv in invoices:
        inv_hash = hash_invoice(str(inv))
        if check_duplicate_invoices(inv_hash, database):
            flags.append(f"Duplicate invoice detected: {inv.get('vendor_name')}")
            risk_score += 30

    # Multiple loans on same property
    property_id = application.get("property_id")
    if property_id:
        existing = [d for d in database if d.get("property_id") == property_id and d.get("loan_id") != application.get("loan_id")]
        if existing:
            flags.append(f"Multiple loans found on same property ({len(existing)} existing)")
            risk_score += 40

    return {
        "risk_score": min(risk_score, 100),
        "flags": flags,
        "checks_run": ["price_anomaly", "quantity_check", "duplicate_invoice", "property_duplicate"],
    }
