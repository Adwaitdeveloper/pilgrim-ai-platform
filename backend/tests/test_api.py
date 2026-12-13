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


def test_heatwave_weather_simulation():
    response = client.post("/api/weather/micro-climate", json={"city":"Delhi","simulation":"heatwave"})
    assert response.status_code == 200
    assert response.json()["temperature_c"] == 42.0
    assert response.json()["fallback"] is True
    assert "SPF 50" in " ".join(response.json()["formulation"]["adjustments"])


def test_visual_screening_controlled_fallback():
    response = client.post("/api/visual-screening?preset=dry_sensitive",
                            files={"file": ("skin.jpg", b"fake-image-data", "image/jpeg")})
    assert response.status_code == 200
    assert response.json()["status"] == "CONTROLLED_FALLBACK"
    assert len(response.json()["tensor_0_to_5"]) == 5
