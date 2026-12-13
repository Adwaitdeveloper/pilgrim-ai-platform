# AI evaluation

The current benchmark is a tiny, hand-authored regression fixture for deterministic triage. It reports exact match only. It is not a statistically meaningful quality estimate.

Production evaluation should version:
- dataset and human-reviewed labels;
- model/provider and model parameters;
- system prompt and schema versions;
- deterministic rule version;
- retrieval corpus and embedding model;
- latency, structured validity, precision/recall/F1, retrieval nDCG/MRR, groundedness and policy violations.

Use human-reviewed ground truth for safety-critical outcomes. LLM-as-judge may be supplementary, never the sole source of truth.
