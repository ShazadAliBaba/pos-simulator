# POS Simulator

A mock restaurant point-of-sale system. Staff log in with a 4-digit PIN, open checks on a 10-table floor map, and send orders that route to Kitchen and Dessert station screens (drinks go to the Dessert station). Checks can be printed as receipts, then paid with a tip and closed to free the table.

Every action is written to an event log, which will later feed a POS health monitor.

**Stack:** FastAPI · PostgreSQL · SQLAlchemy · React + TypeScript + Vite · Tailwind · deployed on Render and Neon.

**Status:** Phase 0: repo and tools.

## Layout

```
backend/    FastAPI API (Python)
frontend/   React + TypeScript app (Vite)
docs/       Project blueprint
```

## Docs

- [Project blueprint](docs/BLUEPRINT.md): scope, architecture, data model, API and build phases.

Setup commands will be added here as each phase introduces them.
