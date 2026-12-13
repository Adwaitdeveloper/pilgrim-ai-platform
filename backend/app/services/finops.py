from ..db import get_connection
def record_usage(provider, event_type, latency, input_tokens, output_tokens, cost, provenance):
    with get_connection() as conn:
        conn.execute("INSERT INTO usage_events(provider,event_type,latency_ms,input_tokens,output_tokens,estimated_cost_inr,provenance) VALUES(?,?,?,?,?,?,?)",
            (provider,event_type,latency,input_tokens,output_tokens,cost,provenance))
def usage_summary():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM usage_events ORDER BY id DESC LIMIT 100").fetchall()
    return {"events":[dict(r) for r in rows], "count":len(rows), "cost_status":"UNAVAILABLE_UNLESS_PROVIDER_PRICING_CONFIGURED"}
def calculate_roi(req):
    tickets_auto = req.monthly_tickets * req.automation_rate_pct / 100
    hours_saved = tickets_auto * req.minutes_per_ticket / 60
    labor_value = hours_saved * req.hourly_cost_inr
    net = labor_value + req.incremental_contribution_inr - req.monthly_ai_cost_inr
    return {"automated_tickets_assumption": round(tickets_auto,2), "human_hours_saved_assumption": round(hours_saved,2),
        "labor_value_inr": round(labor_value,2), "incremental_contribution_assumption_inr": req.incremental_contribution_inr,
        "monthly_ai_cost_assumption_inr": req.monthly_ai_cost_inr, "net_projected_value_inr": round(net,2),
        "roi_pct": round(net/req.monthly_ai_cost_inr*100,2) if req.monthly_ai_cost_inr else None,
        "provenance":"SIMULATED_FROM_USER_INPUT_ASSUMPTIONS"}
