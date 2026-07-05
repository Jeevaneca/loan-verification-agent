"""Vendor/GST Verification Agent — validates vendor legitimacy."""
import requests
from models.schemas import VendorVerification


def verify_gst(gst_number: str) -> dict:
    """Verify GST number via API."""
    # In production, use actual GST API (e.g., mastersindia.co, cleartax, etc.)
    # Simulated response for demo
    if not gst_number or len(gst_number) != 15:
        return {"valid": False, "reason": "Invalid GST format"}

    # Format: 2 digits state + 10 char PAN + 1 entity + Z + 1 check
    try:
        # Placeholder: call GST verification API
        # resp = requests.get(f"{GST_API_URL}/verify/{gst_number}", timeout=10)
        # return resp.json()
        return {
            "valid": True,
            "trade_name": "Verified via API",
            "status": "Active",
            "state": gst_number[:2],
        }
    except Exception as e:
        return {"valid": False, "reason": str(e)}


def verify_vendor(vendor_name: str, gst_number: str, address: str = "") -> VendorVerification:
    """Full vendor verification."""
    gst_result = verify_gst(gst_number)
    gst_valid = gst_result.get("valid", False)
    active = gst_result.get("status") == "Active"

    # Address matching (simplified)
    address_match = True  # Would use geocoding API in production

    # Risk score: lower is better
    risk = 0
    if not gst_valid:
        risk += 40
    if not active:
        risk += 30
    if not address_match:
        risk += 30

    return VendorVerification(
        vendor_name=vendor_name,
        gst_valid=gst_valid,
        active_business=active,
        address_match=address_match,
        risk_score=risk,
    )


def check_duplicate_vendor(gst_number: str, loan_database: list[dict]) -> bool:
    """Check if same vendor GST used across multiple unrelated loans (fraud signal)."""
    matches = [loan for loan in loan_database if loan.get("vendor_gst") == gst_number]
    return len(matches) > 2  # Flag if same vendor in 3+ loans


def verify_all_vendors(invoices: list[dict]) -> dict:
    """Verify all vendors from extracted invoices."""
    results = {"vendors": [], "overall_score": 0, "flags": []}
    scores = []

    for inv in invoices:
        vendor = verify_vendor(
            vendor_name=inv.get("vendor_name", ""),
            gst_number=inv.get("gst_number", ""),
            address=inv.get("vendor_address", ""),
        )
        results["vendors"].append(vendor.model_dump())
        scores.append(100 - vendor.risk_score)

        if vendor.risk_score > 50:
            results["flags"].append(f"High-risk vendor: {vendor.vendor_name} (score: {vendor.risk_score})")

    results["overall_score"] = sum(scores) // max(len(scores), 1)
    return results
