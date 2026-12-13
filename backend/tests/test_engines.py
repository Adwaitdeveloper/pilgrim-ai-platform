from app.services.commerce import audit_claim
from app.services.triage import triage_ticket
from app.services.finops import calculate_roi
from app.services.guardrails import assess_routine
from app.services.retrieval import hybrid_search
from app.services.pipeline import run_pipeline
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


def test_guardrails_detect_retinol_peel_conflict():
    products = [{"name": "Peel", "ingredients": ["AHA/BHA"], "category": "exfoliant"},
                {"name": "Retinol", "ingredients": ["retinol"], "category": "serum"}]
    result = assess_routine(products)
    assert result["clearance"] == "BLOCKED"
    assert result["clashes"]


def test_hybrid_retrieval_is_rrf_and_lexical():
    result = hybrid_search("retinol serum", 3)
    assert result["method"] == "COSINE_PROXY_PLUS_BM25_RRF"
    assert len(result["results"])
    assert "fused_score" in result["results"][0]


def test_medallion_pipeline_materializes_gold():
    result = run_pipeline("catalog")
    assert result["status"] == "COMPLETED"
    assert result["bronze_records"] == result["silver_records"]
    assert result["gold_records"] == result["silver_records"]
    assert result["quality_checks"]["inci_normalization"] == "PASS"
