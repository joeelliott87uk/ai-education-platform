# ai-workshop

A harness to use for AI coding agents.

Currently a blank React and FastAPI scaffold. No database or workshop features yet.

## Requirements

Python 3.11+ and Node.js 22.12+.

## Backend

From the repository root:

```sh
cd backend
python -m venv .venv
```

Activate the environment using `.venv\Scripts\Activate.ps1` (Windows PowerShell) or `source .venv/bin/activate` (macOS/Linux).

```sh
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs

## Frontend

In a second terminal from the repository root:

```sh
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The homepage is intentionally blank.
