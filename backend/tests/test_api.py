from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response=client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_catalog_has_synthetic_provenance():
    response=client.get("/api/catalog")
    assert response.status_code == 200
    assert response.json()["provenance"] == "SYNTHETIC"
    assert len(response.json()["products"]) >= 1

def test_triage_requires_human_review_for_red_flag():
    response=client.post("/api/triage",json={"text":"I have swelling and difficulty breathing"})
    assert response.status_code == 200
    assert response.json()["requires_human_review"] is True

def test_optional_llm_reports_not_configured(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY",raising=False)
    monkeypatch.delenv("LLM_MODEL",raising=False)
    response=client.post("/api/ai/assist",json={"message":"Help me understand this product"})
    assert response.status_code == 200
    assert response.json()["status"] == "NOT_CONFIGURED"
