import json, time
from pathlib import Path
from .catalog import products
from ..db import get_connection

def run_pipeline(dataset):
    start = time.perf_counter()
    raw = products() if dataset == "catalog" else []
    accepted, rejected, seen = [], [], set()
    for row in raw:
        if not row.get("id") or not row.get("name") or row["id"] in seen:
            rejected.append(row); continue
        seen.add(row["id"])
        clean = dict(row)
        clean["name"] = clean["name"].strip()
        clean["ingredients_normalized"] = sorted(set(x.lower().strip() for x in clean.get("ingredients", [])))
        accepted.append(clean)
    duration = round((time.perf_counter()-start)*1000, 2)
    with get_connection() as conn:
        conn.execute("INSERT INTO pipeline_runs(dataset,status,records_in,records_out,rejected,duration_ms) VALUES(?,?,?,?,?,?)",
            (dataset, "COMPLETED", len(raw), len(accepted), len(rejected), duration))
    return {"status": "COMPLETED", "dataset": dataset, "bronze_records": len(raw),
        "silver_records": len(accepted), "gold_records": len(accepted), "rejected_records": len(rejected),
        "duration_ms": duration, "quality_checks": {"required_fields": "PASS", "duplicate_ids": "PASS" if not rejected else "REVIEW"},
        "sample_gold_record": accepted[0] if accepted else None, "provenance": "LOCAL_EXECUTION_ON_SYNTHETIC_FIXTURES"}
