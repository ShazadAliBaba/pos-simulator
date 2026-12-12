# POS Simulator

A mock restaurant point-of-sale system. Staff log in with a 4-digit PIN, open checks on a 10-table floor map, and send orders that route to Kitchen and Dessert station screens (drinks go to the Dessert station). Checks can be printed as receipts, then paid with a tip and closed to free the table.

Every action is written to an event log, which will later feed a POS health monitor.

**Stack:** FastAPI · PostgreSQL · SQLAlchemy · React + TypeScript + Vite · Tailwind · deployed on Render and Neon.

**Status:** Phase 2: database.

## Layout

```
backend/    FastAPI API (Python)
frontend/   React + TypeScript app (Vite)
docs/       Project blueprint
```

## Docs

- [Project blueprint](docs/BLUEPRINT.md): scope, architecture, data model, API and build phases.

Setup commands will be added here as each phase introduces them.

## Local database

Postgres runs in Docker. Set `POSTGRES_PASSWORD` in `.env`, and use the same password inside `DATABASE_URL`.

```powershell
docker compose up -d          # from the repo root: start Postgres
cd backend
alembic upgrade head          # create the tables
python seed.py                # load tables, menu and test employees
```

`GET /health` reports `"database": "ok"` once it can reach Postgres, and returns 503 if it can't.

To browse the data in DBeaver, create a PostgreSQL connection with host `localhost`, port `5432`, and the database, user and password from your `.env` (`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`).

Postgres only reads those values the first time it creates its data volume. To start over with a new password or an empty database, run `docker compose down -v` (this deletes all local data), then repeat the steps above.

The test employees and their PINs are listed in `backend/seed.py`. They are demo values only.
