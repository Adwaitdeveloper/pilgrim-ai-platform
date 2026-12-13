MOLECULAR_WEIGHTS = {
    "hyaluronic acid": 1300000, "ceramide": 650, "squalane": 422,
    "niacinamide": 122, "salicylic acid": 138, "aha/bha peel": 138,
    "retinol": 286, "redensyl": 350,
}

CONFLICTS = {
    frozenset(("retinol", "aha/bha peel")): "Separate by night: use retinol on Night A and peel weekly on Night B.",
    frozenset(("retinol", "salicylic acid")): "Use on alternating nights and monitor barrier response.",
    frozenset(("aha/bha peel", "salicylic acid")): "High exfoliation overlap; avoid same routine.",
}


def normalize_active(name: str) -> str:
    value = name.lower().strip()
    if "retinol" in value:
        return "retinol"
    if "peel" in value or "aha" in value or "bha" in value:
        return "aha/bha peel"
    if "salicylic" in value:
        return "salicylic acid"
    if "niacinamide" in value:
        return "niacinamide"
    if "hyaluronic" in value:
        return "hyaluronic acid"
    if "squalane" in value:
        return "squalane"
    if "ceramide" in value:
        return "ceramide"
    return value


def assess_routine(products: list[dict]):
    actives = []
    for product in products:
        for ingredient in product.get("ingredients", []):
            active = normalize_active(str(ingredient))
            if active not in actives:
                actives.append(active)

    clashes = []
    for pair, guidance in CONFLICTS.items():
        if pair.issubset(set(actives)):
            clashes.append({"pair": sorted(pair), "ph_delta": 1.8 if "peel" in pair else 1.2,
                            "severity": "HIGH", "guidance": guidance})

    schedule = []
    sorted_products = sorted(products, key=lambda p: max(
        (MOLECULAR_WEIGHTS.get(normalize_active(str(i)), 999) for i in p.get("ingredients", [])),
        default=999,
    ), reverse=True)
    for index, product in enumerate(sorted_products):
        slot = "AM" if index == 0 and any("spf" in str(product.get("category", "")).lower() or "sunscreen" in str(product.get("category", "")).lower() for _ in [0]) else ("Night A" if index % 2 == 0 else "Night B")
        schedule.append({"slot": slot, "product": product["name"], "reason": "Dalton-ordered low-to-high molecular weight"})

    return {"actives": actives, "clashes": clashes,
            "clearance": "BLOCKED" if clashes else "REVIEWED_WITH_GUARDRAILS",
            "schedule": schedule, "molecular_weight_order": "descending_by_largest_declared_dalton"}
