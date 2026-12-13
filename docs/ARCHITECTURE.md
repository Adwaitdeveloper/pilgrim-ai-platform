# Architecture

## Current MVP
React/TypeScript SPA → FastAPI REST API → local deterministic service layer → SQLite execution ledger + JSON demo fixtures.

Three navigation modes share one frontend shell:
1. Internal Ops: triage, bundle economics, claim screening, pipeline, retrieval, ROI.
2. Consumer Storefront: synthetic catalog, routine cart, explicit unavailable weather/vision integrations.
3. Interviewer Hub: architecture status, evaluation runner, rollout plan and demo checklist.

## Trust boundaries
- LLM inference is not required and no model provider is enabled by default.
- Deterministic engines own pricing, triage routing, keyword claim screening and ROI arithmetic.
- All product/catalog/regional values are synthetic.
- No medical diagnosis or clinically validated visual score is produced.
- External integrations must be server-side and secrets must never enter frontend bundles.

## Production evolution
Replace JSON catalog with PostgreSQL; add migrations, tenant-aware RBAC, audit controls, verified INCI/product provenance, pgvector and real embedding provider. Add a model gateway only after API credentials, privacy review, budget and evaluation criteria are approved.
