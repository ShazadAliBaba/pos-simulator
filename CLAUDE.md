# CLAUDE.md

## Project

pos-simulator is a mock restaurant POS: PIN login, a 10-table floor map, ordering that routes items to Kitchen and Dessert station screens (drinks go to the Dessert station), receipt printing, and payment with tip and close-out. An event log will later feed a POS health monitor.

The full plan is in `docs/BLUEPRINT.md`. Read it before planning any phase. Work on one phase at a time, in the order listed there.

## Who I am and how to work with me

- I'm learning this stack while I build. Before writing code for a phase, give me a plan: the files you'll create or change and what each one is responsible for. Wait for my approval.
- After you create a file, explain in plain words what it does and how it connects to the rest of the app.
- Keep changes small and focused on the current phase. Don't build ahead.
- If something in the blueprint looks wrong or you'd do it differently, say so and explain why before changing course.
- I develop on Windows. Give terminal commands for PowerShell.

## Stack

- Back end: Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic, pytest
- Database: PostgreSQL (Docker Compose locally, Neon in production)
- Auth: 4-digit PIN hashed with bcrypt, JWT access tokens
- Front end: React + TypeScript + Vite, Tailwind CSS, TanStack Query, React Router
- Hosting: Render (API web service + static site, Oregon region), Neon (Oregon)

## Commands

These get filled in as each phase adds them.

```powershell
# Back end (from backend/)          -- added in Phase 1
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload       # API at http://localhost:8000, docs at /docs

# Database (from repo root)         -- added in Phase 2
docker compose up -d
alembic upgrade head                # run from backend/
python seed.py                      # run from backend/

# Tests (from backend/)             -- added in Phase 3
pytest

# Front end (from frontend/)        -- added in Phase 5
npm install
npm run dev                         # UI at http://localhost:5173
```

## Rules

- Money is always integer cents (`price_cents`, `total_cents`). Never use floats for money.
- Tax, totals, tips and "paid in full" are calculated only on the server. Never trust totals sent from the browser.
- Tax rate is a single setting (default 13% Ontario HST), not hard-coded in several places.
- Table status is calculated from the open check, not stored.
- Business rules live in `backend/app/services/`. Routers stay thin.
- Use type hints in Python and strict mode in TypeScript.
- Secrets live in `.env` only. Never commit `.env`; keep `.env.example` up to date with placeholder values.
- One phase per branch (`phase-N-short-name`). Never commit directly to `main` after Phase 0.
- Every new endpoint gets at least one pytest test.
