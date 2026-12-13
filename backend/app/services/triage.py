import re
from .catalog import products, product_map

SERIOUS = ["swelling", "difficulty breathing", "blistering", "severe pain", "eye exposure"]
ACTIVE_TERMS = ["retinol", "retinal", "aha", "glycolic acid", "salicylic acid", "benzoyl peroxide"]
def triage_ticket(text: str, product_ids=None):
    raw = text.strip()
    redacted = re.sub(r'\b[\w.+-]+@[\w.-]+\.\w+\b', '[REDACTED_EMAIL]', raw)
    redacted = re.sub(r'(?<!\d)(?:\+?91[- ]?)?[6-9]\d{9}(?!\d)', '[REDACTED_PHONE]', redacted)
    low = redacted.lower()
    serious = [term for term in SERIOUS if term in low]
    mentioned = [p for p in products() if p["name"].lower() in low]
    acts = [a for a in ACTIVE_TERMS if a in low]
    if serious:
        status, category = "HUMAN_REVIEW_REQUIRED", "POTENTIALLY_SERIOUS_SYMPTOMS"
        draft = "Thank you for telling us. Please stop using the products involved and seek prompt advice from an appropriate healthcare professional. If you are experiencing an emergency, contact local emergency services. Our team will escalate this report."
    elif len(acts) >= 2:
        status, category = "USE_WITH_CAUTION", "MULTIPLE_ACTIVE_INGREDIENTS_MENTIONED"
        draft = "Thank you for sharing these details. We recommend pausing changes to your routine while our product team reviews the exact products and instructions. Please share the product names and usage frequency."
    elif any(w in low for w in ["dry", "tight", "flaking", "irritat", "redness", "burning"]):
        status, category = "HUMAN_REVIEW_REQUIRED", "POSSIBLE_IRRITATION"
        draft = "We're sorry you're experiencing this. Please pause the product causing discomfort and follow its official label guidance. Our team would like to review the product, frequency and other products used."
    else:
        status, category = "INSUFFICIENT_INFORMATION", "GENERAL_PRODUCT_QUERY"
        draft = "Thanks for reaching out. To help our team review this accurately, please share the exact product name, how often you use it and when the concern started."
    return {"classification": category, "decision": status, "redacted_text": redacted,
        "mentioned_products": [{"id": p["id"], "name": p["name"]} for p in mentioned],
        "detected_actives": acts, "requires_human_review": status == "HUMAN_REVIEW_REQUIRED",
        "confidence": "RULE_MATCH_ONLY_NOT_PROBABILISTIC", "explanation": "Rule-based triage; not a medical assessment.",
        "reply_draft": draft, "provenance": "LOCAL_RULE_ENGINE"}
