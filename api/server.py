"""Loan Verification Agent — FastAPI Server."""
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional
import json

app = FastAPI(title="Loan Verification Agent", version="1.0")


class LoanApplication(BaseModel):
    loan_id: str
    customer_name: str
    loan_amount: float
    claimed_stage: str = "foundation"
    property_id: Optional[str] = None
    documents: list[dict] = []
    bank_transactions: list[dict] = []
    invoices: list[dict] = []
    site_images: list[str] = []


@app.get("/", response_class=HTMLResponse)
async def dashboard():
    return """<!DOCTYPE html>
<html><head><title>Loan Verification Agent</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:system-ui;background:#0f172a;color:#e2e8f0;min-height:100vh;padding:2rem}
.container{max-width:900px;margin:0 auto}
h1{color:#38bdf8;margin-bottom:1rem}
.card{background:#1e293b;border-radius:1rem;padding:1.5rem;margin:1rem 0;border:1px solid #334155}
label{color:#94a3b8;font-size:.85rem;display:block;margin-top:.75rem}
input,textarea,select{width:100%;padding:.5rem;border-radius:.5rem;border:1px solid #334155;background:#0f172a;color:#e2e8f0;margin-top:.25rem}
textarea{min-height:100px}
button{padding:.75rem 1.5rem;background:#6366f1;color:#fff;border:none;border-radius:.5rem;cursor:pointer;margin-top:1rem;font-weight:600}
.result{background:#0f172a;border-radius:.5rem;padding:1rem;margin-top:1rem;white-space:pre-wrap;font-size:.85rem;border:1px solid #334155;display:none}
.score{font-size:2rem;font-weight:700;text-align:center;padding:1rem}
.low{color:#4ade80}.medium{color:#fbbf24}.high{color:#f87171}
</style></head><body>
<div class="container">
<h1>🏦 Loan Verification Agent</h1>
<p style="color:#94a3b8">Multi-agent AI system for construction loan fraud detection</p>
<div class="card">
<h3>Submit Loan Application</h3>
<label>Loan ID</label><input id="loan_id" value="LN12345">
<label>Customer Name</label><input id="customer" value="Ramesh Kumar">
<label>Loan Amount (₹)</label><input id="amount" type="number" value="1000000">
<label>Claimed Construction Stage</label>
<select id="stage"><option>excavation</option><option>foundation</option><option>plinth</option><option selected>superstructure</option><option>roof_slab</option><option>brickwork</option><option>plastering</option><option>finishing</option></select>
<label>Invoice Data (JSON array)</label>
<textarea id="invoices">[{"material":"cement","quantity":"500 bags","unit_price":400,"total":200000,"vendor_name":"Sri Lakshmi Traders","gst_number":"36AABCT1234F1Z5"},{"material":"steel","quantity":"5 tons","unit_price":65000,"total":325000,"vendor_name":"Hyderabad Steel Corp","gst_number":"36BBCDE5678G1Z9"}]</textarea>
<label>Bank Transactions (JSON array)</label>
<textarea id="transactions">[{"date":"2026-06-01","description":"NEFT to Sri Lakshmi Traders Cement","amount":200000},{"date":"2026-06-05","description":"NEFT to Hyderabad Steel Corp","amount":325000},{"date":"2026-06-10","description":"ATM Cash Withdrawal","amount":100000},{"date":"2026-06-15","description":"NEFT Transfer to savings","amount":375000}]</textarea>
<button onclick="verify()">🔍 Run Verification</button>
</div>
<div class="result" id="result"></div>
</div>
<script>
async function verify(){
  const body={loan_id:document.getElementById('loan_id').value,customer_name:document.getElementById('customer').value,loan_amount:+document.getElementById('amount').value,claimed_stage:document.getElementById('stage').value,invoices:JSON.parse(document.getElementById('invoices').value),bank_transactions:JSON.parse(document.getElementById('transactions').value),documents:[],site_images:[]};
  const el=document.getElementById('result');el.style.display='block';el.textContent='⏳ Running multi-agent verification...';
  const r=await fetch('/api/verify',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const data=await r.json();
  const color=data.risk_level==='LOW'?'low':data.risk_level==='MEDIUM'?'medium':'high';
  el.innerHTML=`<div class="score ${color}">Risk Score: ${data.fraud_risk_score}/100 — ${data.risk_level}</div><div class="score" style="font-size:1.5rem">${data.recommendation}</div><pre>${JSON.stringify(data,null,2)}</pre>`;
}
</script></body></html>"""


@app.post("/api/verify")
async def verify_loan(application: LoanApplication):
    """Run full multi-agent verification on a loan application."""
    from agents.risk_engine import run_verification
    result = run_verification(application.model_dump())
    return result.model_dump()


@app.post("/api/verify/quick")
async def quick_verify(
    loan_id: str = Form(...),
    customer_name: str = Form(...),
    loan_amount: float = Form(...),
    invoices_json: str = Form("[]"),
    transactions_json: str = Form("[]"),
):
    """Quick verification from form data."""
    from agents.bank_agent import categorize_transactions, analyze_fund_usage
    from agents.fraud_agent import detect_fraud_signals

    invoices = json.loads(invoices_json)
    transactions = json.loads(transactions_json)

    # Run bank + fraud agents (no images/OCR needed)
    bank_txns = categorize_transactions(transactions)
    bank_result = analyze_fund_usage(loan_amount, bank_txns)
    fraud_result = detect_fraud_signals({"invoices": invoices, "loan_amount": loan_amount})

    combined_score = (bank_result["risk_score"] + fraud_result["risk_score"]) // 2
    return {
        "loan_id": loan_id,
        "customer": customer_name,
        "bank_analysis": bank_result,
        "fraud_analysis": fraud_result,
        "combined_risk_score": combined_score,
        "recommendation": "APPROVE" if combined_score < 30 else "MANUAL_REVIEW" if combined_score < 60 else "REJECT",
    }
