from app.services.commerce import audit_claim
from app.services.triage import triage_ticket
from app.services.finops import calculate_roi
from app.schemas import RoiRequest

def test_serious_symptom_escalates():
    assert triage_ticket("I have swelling and difficulty breathing")["decision"] == "HUMAN_REVIEW_REQUIRED"

def test_email_redacted():
    assert "[REDACTED_EMAIL]" in triage_ticket("Contact me at test@example.com")["redacted_text"]

def test_claim_keyword_flag():
    assert audit_claim("This cures acne")["risk"] == "HIGH_REVIEW"

def test_roi_arithmetic():
    result = calculate_roi(RoiRequest(monthly_tickets=100, automation_rate_pct=50,
        minutes_per_ticket=6, hourly_cost_inr=200, monthly_ai_cost_inr=100))
    assert result["human_hours_saved_assumption"] == 5
    assert result["labor_value_inr"] == 1000
