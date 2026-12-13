# Pilgrim AI — Windows + VS Code setup

This is an independent portfolio MVP inspired by a skincare-commerce use case. It is not affiliated with Pilgrim. Demo catalog and regional data are synthetic. Do not use the demo's ingredient or claim checks as medical, cosmetic-safety, or legal advice.

## 1. Install prerequisites

Install these before opening the project:
- **Python 3.11** (select “Add Python to PATH” during installation)
- **Node.js LTS** (includes npm)
- **Visual Studio Code** and its Python extension

Verify in a VS Code terminal (PowerShell):

```powershell
py --version
node --version
npm --version
```

## 2. Open the project

1. Extract `pilgrim-ai-platform.zip` to a normal folder, for example `C:\Projects\pilgrim-ai-platform`.
2. Open VS Code → **File → Open Folder** → select the extracted `pilgrim-ai-platform` folder (the folder containing `backend`, `frontend`, and `README.md`).
3. Open **Terminal → New Terminal**.

## 3. Start the backend

In the first terminal:

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload
```

If PowerShell blocks activation, run this once in that terminal, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Keep this terminal running. Check the API at `http://127.0.0.1:8000/health` and interactive API docs at `http://127.0.0.1:8000/docs`.

## 4. Start the frontend

Open a **second** VS Code terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite, normally `http://localhost:5173`.

## 5. Add your AI provider key (optional)

The project runs without an AI key. Only the optional **Ask configured AI** assistant needs one.

1. In VS Code Explorer, open `backend/.env.example`.
2. Copy it and name the copy exactly `.env` in the **backend** folder. The final path must be `backend/.env` (not the project root and not `frontend/.env`).
3. Fill the values using the credentials and model name from your chosen OpenAI-compatible provider:

```dotenv
APP_ENV=development
DATABASE_URL=sqlite:///./pilgrim_demo.db
LLM_API_KEY=PASTE_YOUR_SECRET_KEY_HERE
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL=YOUR_PROVIDER_MODEL_NAME
LLM_TIMEOUT_SECONDS=30
```

For the official OpenAI API, use the base URL shown above and a model your account has access to. For another OpenAI-compatible provider, use that provider's documented API base URL and exact model identifier. Do not guess the model name; copy it from the provider dashboard/docs.

4. Save `backend/.env`.
5. Stop the backend with **Ctrl+C**, then start it again using `uvicorn app.main:app --reload` from the activated `backend` terminal.
6. In the app, open the AI assistant panel and send a short test message. If the key/model is missing, the endpoint returns `NOT_CONFIGURED`. If a provider call fails, check the backend terminal and confirm the base URL, model, billing/credits, and key permissions.

**Secret safety:** Never paste API keys into `frontend/.env`, React code, screenshots, GitHub, chat, or source files. The `.gitignore` excludes `.env`. If a key is accidentally exposed, revoke it in the provider dashboard and create a new one. API usage may incur charges; set a provider spending limit where available.

## 6. Run backend tests

With the backend virtual environment activated, from the `backend` folder:

```powershell
pip install -r requirements-dev.txt
$env:PYTHONPATH="."
pytest -q
```

The checked-in tests currently cover API smoke paths and core demo engines. They do not validate live provider billing, model quality, cosmetic safety, or production security.

## 7. Production frontend build check

From the `frontend` folder:

```powershell
npm install
npm run build
```

A successful build creates `frontend/dist`. This build was not independently verified in the packaging environment because npm registry access was unavailable there; run the commands above on your machine and share any error output if it fails.

## 8. Common problems

- **`py` not recognized:** reinstall Python and enable PATH, or use `python` if that command works.
- **`npm` not recognized:** install Node.js LTS and restart VS Code.
- **Port already in use:** stop the other process or run the backend/frontend on another port and update the API base URL as needed.
- **AI returns `NOT_CONFIGURED`:** ensure `backend/.env` exists, values are filled, and backend was restarted.
- **AI returns 502:** verify provider base URL ends with `/v1` (or the provider's documented API root), model identifier, key, account access, and network connectivity. The API intentionally does not return provider error bodies or secrets to the browser.

## What is and is not connected

Implemented: local FastAPI API, React UI, synthetic demo fixtures, rule-based demo workflows, SQLite demo persistence, and an optional OpenAI-compatible chat call. External AI calls require your own credentials.

Not included: real Pilgrim systems/data access, production user authentication/RBAC, verified cosmetic formulation knowledge, clinical advice, live vision inference, live weather/maps, or regulatory/legal approval. Treat this as a portfolio MVP, not a production commerce or consumer-safety system.
