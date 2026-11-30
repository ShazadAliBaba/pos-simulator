# Restaurant POS Simulator — Project Blueprint

Last updated: 2026-11-30

## Overview

Version 1 is a working mock POS. It has a 10-table floor map, 4-digit PIN login, ordering that routes items to a Kitchen screen and a Dessert screen, receipt printing, and payment with tip and close-out. It runs on FastAPI, PostgreSQL and React and is deployed to the web.

The health monitor comes later and watches this POS. The earlier Integration Health Monitor read simulated feeds. This time the POS creates real events (orders sent, tickets bumped, payments taken), so the monitor will have real data to check.

**Goals**

- Understand what each layer does by building one layer at a time.
- Practise the way teams now work: plan with an AI assistant, implement with Claude Code, review every change, commit.
- End with a live demo URL and a public GitHub repo for the portfolio.

**Version 1 scope**

1. Login with a 4-digit PIN.
2. Mock menu: 10 kitchen items, 10 desserts and 10 drinks (coffee and juice).
3. Ordering: items are added to a table's check, then sent; each item appears on its station's screen (Kitchen or Dessert). Drinks go to the Dessert station.
4. Print a receipt.
5. Pay and close: payment method, amount due (items + tax), tip, final total shown, then Close frees the table.

**Not in version 1:** real card processing, real printer hardware, modifiers, split checks, voids and discounts (see Roadmap).

**Assumptions:** CAD currency; tax is one setting, defaulting to Ontario HST at 13%; all money is stored as whole cents.

**Development machine:** Windows; Docker runs on WSL 2.

## Tech stack

The back end is Python, FastAPI, PostgreSQL and REST. The front end is **React + TypeScript + Vite**, styled with Tailwind.

| Layer | Choice | Why |
| --- | --- | --- |
| Back-end language | Python 3.12 or newer | Same as the previous project |
| API framework | FastAPI | Fast to write; generates interactive API docs at /docs |
| Data validation | Pydantic v2 (comes with FastAPI) | Rejects bad input (e.g. a 3-digit PIN) before it reaches the code |
| Database access | SQLAlchemy 2.0 | Maps Python classes to tables and builds safe SQL |
| Schema changes | Alembic | Version control for the schema: every table change is a numbered migration file |
| Database | PostgreSQL | Locally in Docker; hosted on Neon in the cloud |
| Auth | PIN hashed with bcrypt + JWT access token | The PIN is never stored in plain text; the token proves who is logged in on every request |
| Front end | React + TypeScript + Vite | Vite builds a plain static bundle that any host can serve |
| Styling | Tailwind CSS | Quick, consistent styling for touch-sized POS buttons |
| Server data in the UI | TanStack Query | Caches API data and refetches it on a timer, which the station screens need |
| Page routing | React Router | Moves between Login, Floor, Order, Kitchen, Dessert and Payment screens |
| Live updates | Polling every few seconds first, WebSockets later | Polling is simpler to learn; WebSockets are a later upgrade |
| Tests | pytest + FastAPI TestClient | Proves each endpoint works before UI is built on top of it |
| Local services | Docker Compose | Starts Postgres with one command |
| Hosting | Render (API + static site) + Neon (database) | Free tiers; deploy from GitHub. API and database both in the Oregon region |
| Source control and CI | GitHub + GitHub Actions | Runs the tests on every push |

**Why not Next.js?** FastAPI is already the server. With Vite + React, the front end only draws screens and the back end owns all data and rules.

**Hosting limits.** A free Render web service spins down after 15 minutes without traffic and takes about a minute to wake. Render's free Postgres expires after 30 days, so the database goes on Neon (1 GB storage and 100 compute hours per project per month; pauses after 5 minutes idle).

## Architecture

Three layers. Each one only talks to the layer next to it. The browser only draws; the back end owns every rule.

```
┌──────────────────────────────────────────────────────────────┐
│ Browser: React + TypeScript app  ·  Render static site       │
│   Screens  ·  TanStack Query  ·  API client                  │
└──────────────────────────────────────────────────────────────┘
                 ▲  HTTPS requests: JSON + login token
                 ▼
┌──────────────────────────────────────────────────────────────┐
│ FastAPI back end  ·  Render web service                      │
│   Routers ──► Services (all business rules) ──► Models       │
│   Schemas (Pydantic)  ·  Auth (PIN + JWT)  ·  Migrations     │
└──────────────────────────────────────────────────────────────┘
                 ▲  SQL through SQLAlchemy
                 ▼
┌──────────────────────────────────────────────────────────────┐
│ PostgreSQL  ·  Docker on the dev machine, Neon when live     │
│   employees · dining_tables · menu_items · checks            │
│   check_items · tickets · payments · events                  │
└──────────────────────────────────────────────────────────────┘
```

| Part | Layer | Responsible for |
| --- | --- | --- |
| Screens | Browser | Login, Floor map, Order, Kitchen, Dessert, Payment; draws what staff see and tap |
| TanStack Query | Browser | Fetches and caches API data; refetches every few seconds so tables and tickets update |
| API client | Browser | Sends every request to the API and attaches the login token; never touches the database |
| Routers | Back end | One file per area (auth, tables, checks, tickets); turns a request into a function call |
| Services | Back end | Tax, totals, send routing, paid-in-full check; the only place business rules live |
| Auth | Back end | Checks the PIN hash, issues and verifies tokens, locks after 5 wrong tries |
| Schemas (Pydantic) | Back end | Validate data going in and shape data going out |
| Models (SQLAlchemy) | Back end | Python classes mapped to database tables |
| Migrations (Alembic) | Back end | Numbered schema changes, applied in order |

Follow one tap of Send: the API client posts to the checks router. The router hands the request to Services, which checks the rules and saves the tickets through the Models. On its next refresh, the Kitchen screen asks for open tickets and draws the new one.

**Folder layout** (each folder has one job):

```
pos-simulator/
├── backend/
│   ├── app/
│   │   ├── main.py       # creates the app, plugs in the routers
│   │   ├── config.py     # settings read from .env
│   │   ├── db.py         # database connection and sessions
│   │   ├── auth.py       # PIN hashing and tokens
│   │   ├── models/       # SQLAlchemy tables
│   │   ├── schemas/      # Pydantic request and response shapes
│   │   ├── routers/      # endpoints, one file per area
│   │   └── services/     # business rules
│   ├── alembic/          # migrations
│   ├── seed.py           # loads tables, menu, employees
│   └── tests/
├── frontend/
│   └── src/
│       ├── pages/        # one file per screen
│       ├── components/   # table tile, keypad, ticket card
│       ├── api/          # API client and query hooks
│       └── lib/          # money formatting, helpers
├── docs/BLUEPRINT.md
├── CLAUDE.md
└── docker-compose.yml
```

## Data model

Eight tables hold everything. A dining table has many checks over time, but only one open check at a time. A check holds its items, the tickets those items were sent on, and its payments.

| Table | Key columns | Responsible for |
| --- | --- | --- |
| employees | id, name, role (server / manager), pin_hash, failed_attempts, locked_until | Who can log in and what they may do |
| dining_tables | id, number (1 to 10), seats, shape, pos_x, pos_y | The 10 tables and where each sits on the floor map |
| menu_items | id, name, price_cents, department (KITCHEN / DESSERT), category (FOOD / DESSERT / DRINK), active | The mock menu. Department decides which station screen an item goes to; category decides its menu tab. Drinks are category DRINK with department DESSERT |
| checks | id, table_id, server_id, status (OPEN / CLOSED), opened_at, printed_at, closed_at, subtotal_cents, tax_cents, tip_cents, total_cents | One guest bill on one table |
| check_items | id, check_id, menu_item_id, quantity, unit_price_cents, ticket_id (empty until sent), added_at | Each line on the bill; price is copied at order time so later menu price changes don't alter old bills |
| tickets | id, check_id, department, status (NEW / READY), created_at, bumped_at | One "send" to one station; a Send with food plus desserts/drinks creates two tickets |
| payments | id, check_id, method (CASH / DEBIT / CREDIT / GIFT_CARD), amount_cents, tip_cents, created_by, created_at | Money received against a check |
| events | id, type, check_id, details (JSON), duration_ms, created_at | Log of everything that happens: login, order sent, ticket bumped, payment, close. Feeds the activity strip now and the health monitor later |

**Table status is calculated, not stored.** It comes from the table's open check: no check = Available; items but nothing sent = Ordering; tickets sent = Sent; receipt printed = Check printed.

**Money is whole cents.** $12.99 is stored as 1299. Floating-point decimals round badly (0.1 + 0.2 is not exactly 0.3), and a POS cannot be a cent off.

**Seed data** (a script run once): 10 tables in a mix of 2-, 4- and 6-seat sizes, 10 kitchen items, 10 desserts, 10 drinks, and 3 employees (2 servers and 1 manager) with test PINs.

## API endpoints

The front end never touches the database. It calls these endpoints, and the back end applies the rules. Every endpoint except login and health needs the login token.

| Method | Path | What it does |
| --- | --- | --- |
| GET | /health | Reports whether the API and database are up |
| POST | /auth/login | Takes a 4-digit PIN; returns a token and the employee's name and role |
| GET | /auth/me | Returns who is logged in |
| GET | /tables | The 10 tables with status, open check total and time seated |
| GET | /menu | Menu items, filterable by department or category |
| POST | /tables/{id}/checks | Opens a check on a free table |
| GET | /checks/{id} | The check with its items, totals and payments |
| POST | /checks/{id}/items | Adds an item (not yet sent) |
| DELETE | /checks/{id}/items/{item_id} | Removes an item that hasn't been sent |
| POST | /checks/{id}/send | Sends unsent items: one ticket per department |
| GET | /tickets | Open tickets for one department (Kitchen or Dessert screen) |
| POST | /tickets/{id}/bump | Marks a ticket ready and records how long it took |
| GET | /checks/{id}/receipt | Receipt data: items, subtotal, tax, total; records printed_at |
| POST | /checks/{id}/payments | Records method, amount and tip |
| POST | /checks/{id}/close | Closes the check only if paid in full; the table becomes Available |
| GET | /events | Recent events for the activity strip |

**Rules the back end enforces:** no sending an empty order; no removing a sent item (that becomes a void later); no closing a check until payments cover the total; tax and totals are always calculated on the server, never trusted from the browser.

## UI screens

| Screen | What it does | Visual extras |
| --- | --- | --- |
| Login | Number keypad with 4 dots that fill as you type | Shake animation on a wrong PIN; short lock after 5 wrong tries |
| Floor map | 10 tables at fixed spots (squares for 2- and 4-tops, circles for 6-tops), plus landmarks: the Kitchen station, the Dessert station and the door | Colour by status (Available, Ordering, Sent, Check printed); minutes seated; check total and server initials on each table; a legend |
| Order | Menu buttons on the left with Kitchen, Desserts and Drinks tabs; the check on the right with a Send button | Unsent items marked "not sent"; sent items show the time they went; running subtotal, tax and total |
| Kitchen display | Open kitchen tickets as cards: table number, items, quantity | Age timer that turns green → amber → red as the ticket waits (default thresholds to tune); Bump button |
| Dessert display | Same screen for the Dessert station, which also makes drinks; each ticket lists desserts and drinks in separate groups | Same timer and Bump button |
| Receipt | Receipt-shaped view (80 mm wide, like a thermal printer) and the browser's print dialog | Restaurant name, table, server, items, subtotal, HST, total, time |
| Payment and close | Method buttons (Cash, Debit, Credit, Gift card), amount due filled in, tip buttons (15%, 18%, 20%, Custom) | Live final total as the tip changes; Close disabled until payment covers the total; table flashes back to Available on the map |

**On every screen:** a status strip showing API connected, database connected, the logged-in employee, and a feed of the last few events (e.g. "Table 4 sent to Kitchen · 2 items"). This is the first piece of the future health monitor.

**Kitchen and Dessert screens open in their own browser tabs or devices**, like a real KDS.

## Build phases

Thirteen phases, each small enough for one Claude Code session and one Git branch. The back end comes first because the screens depend on it. Don't start a phase until the previous one passes its "done when" check.

1. **Phase 0: Repo and tools**
   - Builds: the repo layout with `backend/`, `frontend/`, `docs/BLUEPRINT.md`, `CLAUDE.md`, `.gitignore`, `.env.example`, `README.md`
   - Learn: how a monorepo is laid out, and why `.env` files never get committed
   - Done when: the layout is pushed to GitHub and Claude Code opens the repo
2. **Phase 1: API skeleton**
   - Builds: a FastAPI app with a `/health` endpoint and settings read from `.env`
   - Learn: what an endpoint is, how a request becomes a response, how /docs is generated
   - Done when: `/docs` opens locally and `/health` returns ok
3. **Phase 2: Database**
   - Builds: Postgres in Docker Compose, SQLAlchemy models for the 8 tables, the first Alembic migration, the seed script
   - Learn: models vs tables, migrations, primary and foreign keys in practice
   - Done when: DBeaver shows 10 tables, 30 menu items and 3 employees
4. **Phase 3: Read endpoints**
   - Builds: `GET /tables` and `GET /menu`, Pydantic response schemas, the first pytest tests
   - Learn: route → service → database layers; why the response shape is separate from the database model
   - Done when: both endpoints return seed data in /docs and the tests pass
5. **Phase 4: PIN login**
   - Builds: PIN hashing, `POST /auth/login`, JWT tokens, protected routes, lockout after 5 wrong tries
   - Learn: hashing vs encryption, what a token carries, how a protected route checks it
   - Done when: right PIN gets a token, wrong PIN gets 401, protected routes refuse requests without a token
6. **Phase 5: Front-end skeleton and login screen**
   - Builds: Vite + React + TypeScript app, Tailwind, React Router, API client, keypad login
   - Learn: components, state, calling an API from the browser, CORS
   - Done when: logging in with a test PIN shows the employee's name
7. **Phase 6: Floor map**
   - Builds: the 10 tables drawn from `pos_x` / `pos_y`, status colours, legend, Kitchen station / Dessert station / door landmarks, open a check from a free table
   - Learn: rendering lists of data, layout from data, polling with TanStack Query
   - Done when: opening a check changes the table's colour and survives a page refresh
8. **Phase 7: Ordering and send**
   - Builds: add and remove items, totals and tax on the server, `POST /send` creating one ticket per department
   - Learn: database transactions (all ticket rows save or none do), business rules on the server
   - Done when: one Send with food, desserts and drinks creates exactly two tickets, with the drinks on the Dessert ticket
9. **Phase 8: Kitchen and Dessert displays**
   - Builds: both ticket screens, age timers, Bump
   - Learn: filtering by department, near-live updates by polling, measuring ticket time
   - Done when: an order sent from one window appears on the right screen in another within a few seconds
10. **Phase 9: Receipt**
    - Builds: receipt endpoint, 80 mm print layout, print button
    - Learn: print stylesheets, formatting money and dates
    - Done when: the print preview looks like a real receipt and the table shows Check printed
11. **Phase 10: Payment, tip and close**
    - Builds: payment screen, tip buttons, `POST /payments`, `POST /close` with its paid-in-full check
    - Learn: validating money flows, why the server recalculates everything
    - Done when: a paid check closes, the table returns to Available, and an underpaid check can't close
12. **Phase 11: Deploy**
    - Builds: Neon database, API on Render, front end as a Render static site, environment variables, CORS for the live URL (Render region: Oregon, matching Neon)
    - Learn: dev vs production settings, running migrations against a cloud database, reading deploy logs
    - Done when: the full flow works from a phone using the public URL
13. **Phase 12: Polish**
    - Builds: status strip and event feed, GitHub Actions running pytest on every push, README with screenshots and a demo GIF
    - Learn: CI, writing a README that recruiters read
    - Done when: the repo is public and the CI badge is green

## Working with Claude Code

One session per phase, same loop each time: plan, approve, build, test, review, commit. The assistant writes the code; the developer stays responsible for what gets merged.

1. Create a branch, e.g. `phase-3-read-endpoints`.
2. Ask for a plan first: "Read docs/BLUEPRINT.md. Plan Phase 3 only. List the files you'll create or change and what each one is responsible for. Don't write code yet."
3. Question the plan, then approve or change it.
4. Let it build, then ask it to run the tests and start the app.
5. Test against the phase's "done when" check, in /docs and in the browser.
6. Read the full diff. Ask about any change you can't explain before committing.
7. Commit with a clear message, push, open a pull request, merge.

## Roadmap after version 1

| Track | Feature | Why it matters |
| --- | --- | --- |
| POS | WebSockets for the Kitchen and Dessert screens | Instant updates instead of polling |
| POS | Modifiers ("no onions", "side salad") | Shows on tickets; real menus need them |
| POS | Seats and split checks | Common real-world request |
| POS | Voids and discounts with manager PIN approval | Role-based access |
| POS | End-of-day report: sales by payment method, tax, tips, voids, discounts | Mirrors real end-of-day reporting |
| POS | Drag-and-drop floor editor | Managers move tables without code |
| Health monitor | Ticket-time alerts per department | Flags a slow kitchen before guests complain |
| Health monitor | Idle-location detection across several simulated locations | Reuses logic from the previous monitor |
| Health monitor | Anomaly checks: void spikes, duplicate payments, checks whose payments don't match the total | Real reconciliation problems |
| Health monitor | Integration status for mock delivery and payment services | Ties to delivery-platform and payment-terminal experience |
