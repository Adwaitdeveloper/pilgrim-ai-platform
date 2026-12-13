from .catalog import product_map, products

def build_bundle(req):
    catalog = product_map()
    chosen = [catalog[x] for x in req.product_ids if x in catalog]
    if not chosen:
        chosen = [p for p in products() if req.concern.lower() in p["concerns"]][:3]
    chosen = [p for p in chosen if p["price_inr"] <= req.budget_inr]
    subtotal = round(sum(p["price_inr"] for p in chosen), 2)
    discount = round(subtotal * req.discount_pct / 100, 2)
    final = round(subtotal - discount, 2)
    cost_known = all(p.get("assumed_cost_inr") is not None for p in chosen)
    cost = sum(p.get("assumed_cost_inr") or 0 for p in chosen)
    gross_profit = round(final - cost, 2) if cost_known else None
    margin = round(gross_profit / final * 100, 2) if cost_known and final else None
    return {"items": chosen, "subtotal_inr": subtotal, "discount_inr": discount, "final_price_inr": final,
        "gross_profit_inr": gross_profit, "gross_margin_pct": margin, "cost_basis": "SYNTHETIC_ASSUMPTION" if cost_known else "UNAVAILABLE",
        "notes": ["All products and prices are synthetic demo fixtures.", "Margin is unavailable unless every item has a declared cost assumption."]}

RISK_TERMS = {
 "MEDICAL_CLAIM": ["cures acne", "treats eczema", "heals psoriasis", "stops hair loss"],
 "GUARANTEE": ["guaranteed results", "permanent results", "works for everyone"],
 "UNSUBSTANTIATED_SUPERIORITY": ["best in india", "clinically proven", "100% effective"]
}
def audit_claim(claim):
    low = claim.lower()
    risks = [k for k, terms in RISK_TERMS.items() if any(t in low for t in terms)]
    return {"claim": claim, "risk": "HIGH_REVIEW" if risks else "NO_RULE_MATCH",
        "categories": risks, "explanation": "Keyword screening only; absence of a match is not legal approval.",
        "suggested_alternative": "Describe the cosmetic function using substantiated, product-specific evidence.",
        "human_legal_review_required": True, "provenance": "VERSIONED_DEMO_RULES_V1"}
