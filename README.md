# 🏦 Loan Verification Agent

Multi-agent AI system for construction loan fraud detection. Validates borrower documents, vendor legitimacy, construction progress, and fund usage before approving housing/construction loans.

## Architecture

```
Customer Application
        ↓
┌─── Orchestrator (Risk Engine) ───┐
│                                   │
│  ┌─────────────┐ ┌────────────┐  │
│  │  Document   │ │   Vendor   │  │
│  │   Agent     │ │   Agent    │  │
│  │ (OCR/LLM)  │ │ (GST API)  │  │
│  └─────────────┘ └────────────┘  │
│                                   │
│  ┌─────────────┐ ┌────────────┐  │
│  │Construction │ │    Bank    │  │
│  │   Agent     │ │   Agent    │  │
│  │ (Vision AI) │ │(Txn Anal.) │  │
│  └─────────────┘ └────────────┘  │
│                                   │
│  ┌─────────────────────────────┐  │
│  │     Fraud Detection Agent   │  │
│  └─────────────────────────────┘  │
│                                   │
│         → Risk Score (0-100)      │
│         → APPROVE / REJECT / REVIEW│
└───────────────────────────────────┘
```

## Agents

| Agent | Purpose | Technology |
|-------|---------|------------|
| Document Agent | OCR + invoice extraction + authenticity check | Tesseract/Textract + LLM |
| Vendor Agent | GST verification, business validation | GST API + address check |
| Construction Agent | Site progress verification from images | Vision AI (GPT-4o) |
| Bank Agent | Fund usage analysis from transactions | Rule-based + pattern matching |
| Fraud Agent | Red flag detection, duplicates, anomalies | Heuristics + cross-reference |
| Risk Engine | Weighted scoring + final recommendation | Orchestrator |

## Risk Scoring

| Parameter | Weight |
|-----------|--------|
| Document Validation | 25% |
| Vendor Verification | 20% |
| Site Verification | 30% |
| Bank Transactions | 20% |
| Fraud Signals | 5% |

| Score | Risk Level | Action |
|-------|-----------|--------|
| 0-30 | LOW | Auto-approve |
| 31-60 | MEDIUM | Manual review |
| 61-100 | HIGH | Reject |

## Quick Start

```bash
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."
uvicorn api.server:app --reload --port 8000
```

Open http://localhost:8000 for the web dashboard.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web dashboard |
| POST | `/api/verify` | Full multi-agent verification |
| POST | `/api/verify/quick` | Quick bank + fraud check only |

## Sample Request

```json
{
  "loan_id": "LN12345",
  "customer_name": "Ramesh Kumar",
  "loan_amount": 1000000,
  "claimed_stage": "superstructure",
  "invoices": [
    {"material": "cement", "quantity": "500 bags", "unit_price": 400, "total": 200000, "vendor_name": "Sri Lakshmi Traders", "gst_number": "36AABCT1234F1Z5"}
  ],
  "bank_transactions": [
    {"date": "2026-06-01", "description": "NEFT to Sri Lakshmi Traders Cement", "amount": 200000},
    {"date": "2026-06-10", "description": "ATM Cash Withdrawal", "amount": 800000}
  ]
}
```

## Technologies

- **Python** + FastAPI
- **OCR**: Tesseract / AWS Textract
- **LLM**: OpenAI GPT-4o / AWS Bedrock Claude
- **Vision AI**: GPT-4o (image analysis)
- **Database**: PostgreSQL (production)
- **APIs**: GST Verification, PAN, Aadhaar eKYC

## Use Cases

- Housing finance companies (HFCs)
- NBFCs issuing construction loans
- Banks with home loan portfolios
- Post-disbursement monitoring
- Construction milestone-linked disbursement validation
