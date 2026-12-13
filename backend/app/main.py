
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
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
        raise HTTPException(
            502,
            "AI provider request failed; check server logs and provider configuration"
        ) from exc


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
    return build_bundle(req)


@app.post("/api/claims/audit")
def claim_audit(payload: dict):
    claim = str(payload.get("claim", "")).strip()

    if not claim:
        raise HTTPException(422, "claim is required")

    return audit_claim(claim)


@app.post("/api/pipeline/run")
def pipeline(req: PipelineRequest):
    return run_pipeline(req.dataset or "catalog")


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
    return hybrid_search(req.query, req.limit)


@app.post("/api/evaluation/run")
def evaluation(req: EvaluationRequest):
    return run_evaluation(req.dataset_version)


@app.post("/api/finops/roi")
def roi(req: RoiRequest):
    return calculate_roi(req)


@app.get("/api/finops/usage")
def usage():
    return usage_summary()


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
async def visual_screening(file: UploadFile = File(...)):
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

    return {
        "status": "UNAVAILABLE",
        "provenance": "NO_VISION_PROVIDER_CONFIGURED",
        "message": (
            "Image validated but not retained or clinically assessed. "
            "Configure and evaluate a vision provider before enabling observations."
        )
    }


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
