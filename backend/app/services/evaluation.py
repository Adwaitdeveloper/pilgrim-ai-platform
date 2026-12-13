from .triage import triage_ticket
CASES = [
 {"text":"My skin feels dry and tight after using glycolic acid", "expected":"POSSIBLE_IRRITATION"},
 {"text":"I have swelling and difficulty breathing", "expected":"POTENTIALLY_SERIOUS_SYMPTOMS"},
 {"text":"Can you explain how to use the moisturizer?", "expected":"GENERAL_PRODUCT_QUERY"}
]
def run_evaluation(version):
    correct = 0; rows=[]
    for c in CASES:
        got = triage_ticket(c["text"])["classification"]
        ok = got == c["expected"]; correct += int(ok)
        rows.append({"input": c["text"], "expected": c["expected"], "actual": got, "passed": ok})
    return {"dataset_version": version, "cases": len(rows), "passed": correct,
        "accuracy": round(correct/len(rows), 4), "results": rows,
        "warning": "Tiny hand-authored demonstration benchmark; not a production quality claim."}
