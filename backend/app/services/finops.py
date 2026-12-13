from ..db import get_connection

API_COSTS_INR = {"llm": 0.18, "vision": 0.75, "embeddings": 0.08, "weather": 0.0,
                 "ticket_triage": 0.02, "pipeline": 0.03, "retrieval": 0.04}


def record_usage(provider, event_type, latency, input_tokens, output_tokens, cost, provenance):
    estimated_cost = cost if cost is not None else API_COSTS_INR.get(event_type, 0.0)
    with get_connection() as conn:
        conn.execute("INSERT INTO usage_events(provider,event_type,latency_ms,input_tokens,output_tokens,estimated_cost_inr,provenance) VALUES(?,?,?,?,?,?,?)",
                     (provider, event_type, latency, input_tokens, output_tokens, estimated_cost, provenance))


def usage_summary():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM usage_events ORDER BY id DESC LIMIT 100").fetchall()
    events = [dict(r) for r in rows]
    breakdown = {}
    for event in events:
        key = event["event_type"]
        breakdown[key] = breakdown.get(key, 0) + float(event["estimated_cost_inr"] or 0)
    return {"events": events, "count": len(events), "total_cost_inr": round(sum(breakdown.values(), 0), 4),
            "breakdown_inr": {key: round(value, 4) for key, value in breakdown.items()},
            "cost_status": "ESTIMATED_LOCAL_RATES"}


def calculate_roi(req):
    tickets_auto = req.monthly_tickets * req.automation_rate_pct / 100
    hours_saved = tickets_auto * req.minutes_per_ticket / 60
    labor_value = hours_saved * req.hourly_cost_inr
    net = labor_value + req.incremental_contribution_inr - req.monthly_ai_cost_inr
    intercepted_revenue = req.monthly_tickets * (req.automation_rate_pct / 100) * 1190
    roi_multiple = round((net + intercepted_revenue) / req.monthly_ai_cost_inr, 2) if req.monthly_ai_cost_inr else None
    return {"automated_tickets_assumption": round(tickets_auto, 2), "human_hours_saved_assumption": round(hours_saved, 2),
            "labor_value_inr": round(labor_value, 2), "incremental_contribution_assumption_inr": req.incremental_contribution_inr,
            "intercepted_revenue_assumption_inr": round(intercepted_revenue, 2), "monthly_ai_cost_assumption_inr": req.monthly_ai_cost_inr,
            "net_projected_value_inr": round(net, 2), "roi_pct": round(net / req.monthly_ai_cost_inr * 100, 2) if req.monthly_ai_cost_inr else None,
            "roi_multiple": roi_multiple, "provenance": "LIVE_USER_INPUT_SIMULATION"}
