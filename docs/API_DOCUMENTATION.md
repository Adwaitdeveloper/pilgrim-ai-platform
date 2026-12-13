# API documentation

Base URL: `http://127.0.0.1:8000`

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/ai/assist` | Optional OpenAI-compatible assistant; requires server-side credentials |
| GET | `/api/health` | Health and demo provenance |
| GET | `/api/catalog` | Synthetic product/ingredient fixtures |
| POST | `/api/triage` | Rule-based ticket triage |
| POST | `/api/bundles` | Deterministic bundle arithmetic |
| POST | `/api/claims/audit` | Demo keyword claim screening |
| POST | `/api/pipeline/run` | Execute local catalog validation |
| GET | `/api/pipeline/runs` | Recent pipeline run ledger |
| POST | `/api/retrieval/search` | Catalog hybrid-style retrieval |
| POST | `/api/evaluation/run` | Run small triage fixture benchmark |
| POST | `/api/finops/roi` | Hypothetical ROI calculation |
| GET | `/api/finops/usage` | Local execution usage events |
| GET | `/api/regional` | Synthetic regional aggregates |
| GET | `/api/export/regional.csv` | CSV export |
| POST | `/api/visual-screening` | Validate upload; returns inference unavailable |
| GET | `/api/architecture` | Implemented/planned component status |

Interactive schema: `/docs`.
