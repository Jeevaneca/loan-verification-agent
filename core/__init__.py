import os

# Risk scoring weights
WEIGHTS = {
    "document_validation": 0.25,
    "vendor_verification": 0.20,
    "site_verification": 0.30,
    "bank_transactions": 0.20,
    "fraud_signals": 0.05,
}

# Thresholds
LOW_RISK_MAX = 30
MEDIUM_RISK_MAX = 60

# Material cost benchmarks (INR per unit)
MATERIAL_BENCHMARKS = {
    "cement": {"unit": "bag", "min_price": 350, "max_price": 450},
    "steel": {"unit": "ton", "min_price": 55000, "max_price": 75000},
    "bricks": {"unit": "1000", "min_price": 5000, "max_price": 8000},
    "sand": {"unit": "ton", "min_price": 1500, "max_price": 3000},
    "aggregate": {"unit": "ton", "min_price": 1200, "max_price": 2500},
}

# LLM config
LLM_BACKEND = os.environ.get("LLM_BACKEND", "openai")
OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o")

# GST API (placeholder)
GST_API_URL = os.environ.get("GST_API_URL", "https://api.gst.gov.in")
