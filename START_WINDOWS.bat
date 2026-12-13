@echo off
setlocal
start "Pilgrim AI Backend" cmd /k "cd /d %~dp0backend && if not exist .venv python -m venv .venv && call .venv\Scripts\activate && pip install -r requirements.txt && uvicorn app.main:app --reload"
timeout /t 3 >nul
start "Pilgrim AI Frontend" cmd /k "cd /d %~dp0frontend && npm install && npm run dev"
