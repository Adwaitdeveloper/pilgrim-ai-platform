# Development status

## Implemented in this generated MVP
- Unified 3-mode React UI.
- FastAPI endpoints and synthetic catalog.
- Rule-based ticket triage and escalation path.
- Bundle pricing and declared synthetic cost arithmetic.
- Demo marketing claim keyword checks.
- Executable local validation/normalization pipeline.
- Lexical retrieval with transparent score proxy.
- Small triage evaluation fixture.
- ROI simulator and SQLite usage/pipeline ledgers.
- Synthetic regional CSV export.

## Deferred / unavailable
- Real product/company integration and authorization.
- Verified compatibility/formulation corpus and regulatory review.
- Live vision model integration.
- Real embeddings, pgvector, hybrid retrieval over verified documents.
- Live weather and map layers.
- Authentication/RBAC, production hardening and deployment.

## Verification
- Frontend dependencies are pinned to explicit versions; `npm run build` is the production build command.
- Backend tests include API smoke tests and optional-provider configuration behavior.
- Optional OpenAI-compatible chat endpoint: `POST /api/ai/assist`; configure server-side `LLM_API_KEY`, `LLM_MODEL`, and optionally `LLM_BASE_URL`. No key is bundled in the browser.
- Docker frontend uses a multi-stage production build and Nginx static serving. Docker Compose is provided.
- Backend tests were re-run against the extracted ZIP: 8 passed. Python bytecode compilation passed.
- Frontend production build, live provider calls, and container deployment were not verified in the packaging environment. Frontend npm installation was blocked by unavailable registry/network access; run the steps in `GETTING_STARTED.md`.
