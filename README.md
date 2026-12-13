
# PILGRIM AI — Catalog & Formulation Intelligence Platform

A greenfield, runnable portfolio MVP inspired by the supplied engineering specification. It is an independent demonstration and is **not affiliated with or authorized by Pilgrim**.

## What works
- Unified React/TypeScript UI with three modes: Internal Ops, Consumer Storefront, Interviewer Hub.
- FastAPI backend with product catalog, ticket triage, deterministic ingredient compatibility, bundle economics, claim-risk checks, pipeline execution, hybrid retrieval, evaluation, FinOps and simulation endpoints.
- Clearly labelled synthetic catalog, ticket and regional data.
- Deterministic business calculations and rules. LLM calls are optional and disabled by default.
- SQLite persistence for pipeline runs and usage events.
- CSV export, tests, Docker Compose and environment templates.

## Important limitations
This is a substantial MVP, not a production deployment. Authentication/RBAC, real commercial catalog feeds, validated cosmetic compatibility rules, live weather, vision inference, managed vector storage, and legal/regulatory approval require real data, credentials and review. The application does not diagnose medical conditions. Demo data is synthetic.

## Quick start (Windows PowerShell)
### Backend
```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```
API: http://127.0.0.1:8000 — Swagger: http://127.0.0.1:8000/docs

### Frontend (new terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

Set `VITE_API_BASE_URL=http://127.0.0.1:8000` in `frontend/.env` if needed.

## Optional AI provider
The platform works without an LLM. To enable OpenAI-compatible chat generation, copy `backend/.env.example` to `backend/.env` and set `LLM_API_KEY`, `LLM_BASE_URL`, and `LLM_MODEL`. Call `POST /api/ai/assist` with `{"message":"..."}`. Never put provider keys in frontend environment variables. Provider token usage is recorded when returned; monetary cost remains unavailable unless pricing is configured. The frontend build is pinned; run `npm install` then `npm run build`.

## Tests and production build
```powershell
cd backend
pip install -r requirements-dev.txt
$env:PYTHONPATH="."
pytest -q
cd ..\frontend
npm install
npm run build
```

## Docker deployment
Copy `backend/.env.example` to `backend/.env`, configure secrets if needed, then run from the project root:
```powershell
docker compose up --build -d
```
Frontend: http://localhost:5173 · API: http://localhost:8000/docs

## Project structure
- `backend/app/`: API, schemas, services, rules, data pipeline and persistence.
- `backend/data/`: synthetic demo fixtures.
- `frontend/src/`: React application and feature modules.
- `docs/`: architecture, API, data dictionary, evaluation and security notes.
