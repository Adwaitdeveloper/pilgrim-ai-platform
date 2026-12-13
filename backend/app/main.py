
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from io import StringIO
import csv
import json
import time
import uuid

from .schemas import (
    TicketRequest,
    BundleRequest,
    PipelineRequest,
    SearchRequest,
    EvaluationRequest,
    RoiRequest
)

from .services.catalog import products, ingredients
from .services.triage import triage_ticket
from .services.commerce import build_bundle, audit_claim
from .services.pipeline import run_pipeline
from .services.retrieval import hybrid_search
from .services.evaluation import run_evaluation
from .services.finops import calculate_roi, record_usage, usage_summary
from .services.llm import generate_reply
from .services.weather import get_micro_climate, formulation_score
from .services.guardrails import assess_routine
from .services.vision import screen_image
from .db import init_db, get_connection


app = FastAPI(
    title="Pilgrim AI Intelligence Platform",
    version="0.1.0",
    description="Independent portfolio demonstration; synthetic data is labelled."
)


# CORS configuration for public demo deployment
# Allows the deployed frontend to communicate with the backend.
# This demo does not use cookie-based authentication.

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


init_db()


@app.post("/api/ai/assist")
async def ai_assist(payload: dict):
    message = str(payload.get("message", "")).strip()

    if not message or len(message) > 5000:
        raise HTTPException(
            422,
            "message must contain 1–5000 characters"
        )

    try:
        result = await generate_reply(
            message,
            str(payload.get("context", ""))
        )

        if result.get("status") == "COMPLETED":
            usage = result.get("usage", {})

            record_usage(
                result.get("model", "configured-llm"),
                "ai_assist",
                0,
                usage.get("prompt_tokens") or 0,
                usage.get("completion_tokens") or 0,
                None,
                result.get("provenance", "EXTERNAL")
            )

        return result

    except Exception as exc:
        record_usage("configured-llm", "llm", 0, 0, 0, None, "FALLBACK_PROVIDER_ERROR")
        return {"status": "FALLBACK", "answer": None,
                "message": "The live provider is unavailable or rate-limited. Deterministic fallback remains active.",
                "model": str(payload.get("model", "unavailable")), "provenance": "GRACEFUL_FALLBACK"}


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "mode": "DEMO",
        "data_provenance": "SYNTHETIC_FIXTURES"
    }


@app.get("/api/catalog")
def get_catalog():
    return {
        "products": products(),
        "ingredients": ingredients(),
        "provenance": "SYNTHETIC"
    }


@app.post("/api/triage")
def triage(req: TicketRequest):
    started = time.perf_counter()

    result = triage_ticket(req.text, req.product_ids)

    latency = round(
        (time.perf_counter() - started) * 1000,
        2
    )

    record_usage(
        "local-rule-engine",
        "ticket_triage",
        latency,
        0,
        0,
        None,
        "LIVE_LOCAL"
    )

    result["latency_ms"] = latency

    return result


@app.post("/api/bundles")
def bundle(req: BundleRequest):
    result = build_bundle(req)
    guardrails = assess_routine(result["items"])
    result["guardrails"] = guardrails
    record_usage("local-rule-engine", "bundle", 0.5, 0, 0, None, "LIVE_LOCAL")
    return result


@app.post("/api/claims/audit")
def claim_audit(payload: dict):
    claim = str(payload.get("claim", "")).strip()

    if not claim:
        raise HTTPException(422, "claim is required")

    return audit_claim(claim)


@app.post("/api/pipeline/run")
def pipeline(req: PipelineRequest):
    started = time.perf_counter()
    result = run_pipeline(req.dataset or "catalog")
    latency = round((time.perf_counter() - started) * 1000, 2)
    record_usage("local-medallion-engine", "pipeline", latency, 0, 0, None, "LIVE_LOCAL")
    result["latency_ms"] = latency
    return result


@app.get("/api/pipeline/runs")
def pipeline_runs():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM pipeline_runs ORDER BY id DESC LIMIT 20"
        ).fetchall()

    return {
        "runs": [dict(r) for r in rows]
    }


@app.post("/api/retrieval/search")
def retrieval(req: SearchRequest):
    started = time.perf_counter()
    result = hybrid_search(req.query, req.limit)
    latency = round((time.perf_counter() - started) * 1000, 2)
    record_usage("local-hybrid-engine", "retrieval", latency, 0, 0, None, "LIVE_LOCAL")
    result["latency_ms"] = latency
    return result


@app.post("/api/evaluation/run")
def evaluation(req: EvaluationRequest):
    started = time.perf_counter()
    result = run_evaluation(req.dataset_version)
    latency = round((time.perf_counter() - started) * 1000, 2)
    result["latency_ms"] = latency
    record_usage("local-judge-engine", "llm", latency, 0, 0, None, "DETERMINISTIC_JUDGE")
    return result


@app.post("/api/finops/roi")
def roi(req: RoiRequest):
    return calculate_roi(req)


@app.get("/api/finops/usage")
def usage():
    return usage_summary()


@app.post("/api/guardrails/routine")
def routine_guardrails(payload: dict):
    names = payload.get("product_ids", [])
    catalog = {p["id"]: p for p in products()}
    selected = [catalog[name] for name in names if name in catalog]
    return assess_routine(selected)


@app.post("/api/weather/micro-climate")
async def weather(payload: dict):
    started = time.perf_counter()
    climate = await get_micro_climate(
        str(payload.get("city", "Mumbai")),
        payload.get("latitude"), payload.get("longitude"),
        payload.get("simulation")
    )
    latency = round((time.perf_counter() - started) * 1000, 2)
    climate["latency_ms"] = latency
    climate["formulation"] = formulation_score(climate)
    record_usage(climate["provider"], "weather", latency, 0, 0, climate["cost_inr"], climate["provenance"])
    return climate


@app.get("/api/regional")
def regional():
    path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "regional_demo.json"
    )

    return {
        "rows": json.loads(path.read_text()),
        "provenance": "SYNTHETIC"
    }


@app.get("/api/export/regional.csv")
def export_regional():
    rows = regional()["rows"]

    stream = StringIO()

    writer = csv.DictWriter(
        stream,
        fieldnames=list(rows[0].keys())
    )

    writer.writeheader()
    writer.writerows(rows)

    stream.seek(0)

    return StreamingResponse(
        iter([stream.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=regional_synthetic_demo.csv"
        }
    )


@app.post("/api/visual-screening")
async def visual_screening(file: UploadFile = File(...), preset: str = "dry_sensitive"):
    # No diagnostic inference in this demo.
    # Validate the image and return a safe unavailable state.

    if file.content_type not in {
        "image/jpeg",
        "image/png",
        "image/webp"
    }:
        raise HTTPException(
            415,
            "Only JPEG, PNG or WEBP images are accepted."
        )

    data = await file.read()

    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(
            413,
            "Image exceeds 5 MB."
        )

    started = time.perf_counter()
    result = screen_image(data, preset)
    latency = round((time.perf_counter() - started) * 1000, 2)
    result["latency_ms"] = latency
    record_usage("controlled-vision-fallback", "vision", latency, 0, 0, 0.75, result["provenance"])
    return result


@app.post("/api/regional/campaign")
def regional_campaign(payload: dict):
    city = str(payload.get("city", "Mumbai"))
    concern = str(payload.get("concern", "hydration"))
    return {"city": city, "concern": concern,
            "channel_mix": {"online_pct": 72, "offline_pct": 28},
            "campaign": f"Deploy {concern} education across {city} college hubs and beauty retail partners.",
            "creative_angles": ["Climate-specific barrier care", "Verified INCI transparency", "Same-day local delivery"],
            "provenance": "DETERMINISTIC_DEMO_CAMPAIGN"}


@app.get("/api/export/executive.json")
def export_executive_json():
    payload = {"platform": "Pilgrim AI Formulation & Catalog Intelligence",
               "health": health(), "pipeline": run_pipeline("catalog"),
               "usage": usage_summary(), "regional": regional(),
               "provenance": "SYNTHETIC_DEMO_EXECUTIVE_REPORT"}
    return JSONResponse(payload, headers={"Content-Disposition": "attachment; filename=pilgrim_executive_report.json"})


@app.get("/api/architecture")
def architecture():
    return {
        "nodes": [
            "Data Sources",
            "Bronze Ingestion",
            "Silver Validation",
            "Gold Curated Data",
            "Hybrid Retrieval",
            "Deterministic Guardrails",
            "Structured AI Gateway",
            "Evaluation Harness",
            "Business APIs",
            "Three UI Modes",
            "Usage Ledger"
        ],
        "edges": [
            [i, i + 1] for i in range(10)
        ],
        "implemented": [
            "Silver validation",
            "deterministic guardrails",
            "local lexical+dense-like retrieval",
            "evaluation fixtures",
            "usage ledger"
        ],
        "planned": [
            "managed pgvector",
            "production authentication",
            "vision inference",
            "live weather"
        ]
    }
