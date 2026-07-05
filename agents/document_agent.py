"""Document Verification Agent — OCR + validation of loan documents."""
import json
from models.schemas import InvoiceItem


def extract_text_from_image(image_path: str) -> str:
    """Extract text from document image using OCR."""
    try:
        import pytesseract
        from PIL import Image
        img = Image.open(image_path)
        return pytesseract.image_to_string(img)
    except Exception:
        return ""


def extract_text_with_textract(image_bytes: bytes) -> str:
    """Extract text using AWS Textract for better accuracy."""
    import boto3
    client = boto3.client("textract")
    resp = client.detect_document_text(Document={"Bytes": image_bytes})
    return "\n".join(block["Text"] for block in resp["Blocks"] if block["BlockType"] == "LINE")


def parse_invoice_with_llm(text: str) -> list[InvoiceItem]:
    """Use LLM to extract structured invoice data from OCR text."""
    from utils.llm import ask_llm
    prompt = f"""Extract invoice items from this text. Return JSON array with:
- material: material name (cement, steel, bricks, sand, etc.)
- quantity: quantity with unit
- unit_price: price per unit in INR
- total: total amount in INR
- vendor_name: vendor/supplier name
- gst_number: GST number if present
- invoice_date: date if present

Text:
{text[:3000]}

Return valid JSON array only."""
    result = ask_llm(prompt)
    try:
        items = json.loads(result)
        return [InvoiceItem(**item) for item in items]
    except (json.JSONDecodeError, Exception):
        return []


def validate_document(text: str) -> dict:
    """Check document authenticity signals."""
    from utils.llm import ask_llm
    prompt = f"""Analyze this document text for authenticity. Check:
1. Is it a genuine invoice/bill format?
2. Are there signs of editing/tampering (inconsistent fonts, misaligned text)?
3. Is the date recent (within 6 months)?
4. Does it have standard fields (invoice number, GST, vendor address)?

Return JSON: {{"genuine": bool, "confidence": 0-100, "issues": [list of concerns]}}

Document text:
{text[:2000]}"""
    result = ask_llm(prompt)
    try:
        return json.loads(result)
    except Exception:
        return {"genuine": False, "confidence": 0, "issues": ["Unable to parse document"]}


def verify_documents(documents: list[dict]) -> dict:
    """Main entry: verify all submitted documents."""
    results = {"invoices": [], "validation_score": 0, "flags": []}
    total_score = 0

    for doc in documents:
        text = doc.get("text") or extract_text_from_image(doc.get("path", ""))
        if not text:
            results["flags"].append(f"Unable to read document: {doc.get('name', 'unknown')}")
            continue

        validity = validate_document(text)
        invoices = parse_invoice_with_llm(text)

        if not validity.get("genuine"):
            results["flags"].append(f"Document may not be genuine: {validity.get('issues', [])}")
        else:
            total_score += validity.get("confidence", 0)

        results["invoices"].extend(invoices)

    results["validation_score"] = total_score // max(len(documents), 1)
    return results
