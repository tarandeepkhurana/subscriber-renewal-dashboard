# Subscription Tracker & Renewal Dashboard

A personal-finance dashboard that aggregates recurring SaaS and streaming subscriptions,
tracks renewal dates, and monitors monthly cash-flow burn.

**Stack:** FastAPI (Python 3.13) backend · vanilla HTML/CSS/ES-modules frontend · no build step.

> All business logic — cost normalisation, days-until-renewal maths, validation, state
> changes and metric aggregation — runs on the server. The frontend only renders what
> the API returns and forwards user interactions.

![Subscription Tracker dashboard](docs/dashboard.png)

*Two `Renewing Soon` rows inside the 7-day window, one paused row greyed out and excluded
from the burn rate, and yearly plans normalised to a monthly rate ($599.88/yr → $49.99).*

---

## Run it

The backend also serves the frontend, so this is a single command on a single port.

**Windows (PowerShell)**

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
cd backend
..\venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

**macOS / Linux**

```bash
python3 -m venv venv
venv/bin/pip install -r requirements.txt
cd backend
../venv/bin/python -m uvicorn app.main:app --reload --port 8000
```

Then open <http://127.0.0.1:8000> — the interactive API docs are at `/docs`.

Run the unit tests from the repo root:

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v   # macOS/Linux: venv/bin/python
```

Optional — freeze the "current date" that the renewal maths is evaluated against, which
makes a demo reproducible:

```powershell
$env:REFERENCE_DATE = "2026-08-24"    # macOS/Linux: export REFERENCE_DATE=2026-08-24
```

---

## Feature map

| Requirement | Where it lives |
| --- | --- |
| Entry form (name, currency cost, cycle dropdown, date-picker) | [frontend/index.html](frontend/index.html), [entryForm.js](frontend/js/components/entryForm.js) |
| Metrics row (Monthly Burn Rate, Upcoming Renewals count) | [metricsPanel.js](frontend/js/components/metricsPanel.js) ← `GET /api/v1/dashboard` |
| Subscription grid + amber **Renewing Soon** badge | [subscriptionTable.js](frontend/js/components/subscriptionTable.js), [styles.css](frontend/css/styles.css) |
| Active / Paused toggle switch | [subscriptionTable.js](frontend/js/components/subscriptionTable.js) → `PATCH /subscriptions/{id}/status` |
| **Cost Uniformity Engine** | [backend/app/services/cost_engine.py](backend/app/services/cost_engine.py) |
| **Date Intersect Calculator** | [backend/app/services/renewal_calculator.py](backend/app/services/renewal_calculator.py) |
| Validation | [backend/app/schemas/subscription.py](backend/app/schemas/subscription.py) (Pydantic) |
| Engine unit tests | [tests/test_engines.py](tests/test_engines.py) (8 tests, stdlib `unittest`) |

### Cost Uniformity Engine
Yearly plans are divided by `months_per_year` (12) to a monthly equivalent before any
metric is computed, so a $599.88/year plan and a $15.49/month plan are directly
comparable. `total_monthly_burn` sums the monthly equivalents of **active rows only**.

### Date Intersect Calculator
Each parsed `next_renewal_date` is differenced against one fixed reference date
(`settings.reference_date`) to get an exact `days_until_renewal`. The urgent criteria is
`0 <= days <= 7` (inclusive both ends) → `renewing_soon`; anything already past →
`overdue`. The alert count only counts active rows, since a paused plan will not bill.

### The Vibe Check — pause as a savings simulation
Toggling a row calls `PATCH /api/v1/subscriptions/{id}/status`. The server **flips state,
it never deletes the record** — the row stays in the collection with `status: "paused"`.
The re-fetched dashboard then excludes it from `total_monthly_burn` and reports it under
`potential_monthly_savings`, while the frontend greys the row out (`.row--paused`
opacity + grayscale) and the burn-rate card animates to its new value.

---

## API

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/v1/dashboard` | Metrics + enriched grid rows in one round trip |
| `GET` | `/api/v1/dashboard/metrics` | Headline metrics only |
| `GET` | `/api/v1/subscriptions` | List (sorted by next renewal) |
| `POST` | `/api/v1/subscriptions` | Create from the entry form |
| `GET` | `/api/v1/subscriptions/{id}` | Fetch one |
| `PATCH` | `/api/v1/subscriptions/{id}/status` | Set or flip Active/Paused |
| `DELETE` | `/api/v1/subscriptions/{id}` | Stop tracking |
| `GET` | `/health` | Liveness + active reference date |

Errors use one envelope: `{"error": {"message": "...", "details": [{"field", "message"}]}}`.

---

## Architecture

```
.
├── requirements.txt
├── README.md
├── docs/dashboard.png       # screenshot used above
├── tests/test_engines.py    # unit tests for both rule engines
├── backend/
└── frontend/

backend/app/
├── main.py                  # app factory, CORS, static mount, error handlers
├── core/
│   ├── config.py            # alert window, months/year, currency, reference date
│   └── exceptions.py        # domain errors → uniform HTTP envelope
├── models/subscription.py   # entity: what gets stored (nothing derived)
├── schemas/subscription.py  # Pydantic request/response contracts + validation
├── repositories/            # in-memory store behind a narrow interface
├── services/
│   ├── cost_engine.py       # Cost Uniformity Engine
│   ├── renewal_calculator.py# Date Intersect Calculator
│   └── subscription_service.py  # orchestration + read-model enrichment
└── api/
    ├── deps.py              # dependency wiring (single composition root)
    └── v1/endpoints/        # thin HTTP adapters: subscriptions, dashboard

frontend/
├── index.html
├── css/styles.css
└── js/
    ├── app.js                    # controller: fetch → render
    ├── services/api.js           # HTTP client
    ├── components/               # entryForm, metricsPanel, subscriptionTable
    └── utils/format.js           # money/date display helpers only
```

**Why this shape:** stored state (`models`) is kept separate from derived state
(`services`), so a monthly figure can never go stale in storage. Endpoints hold no rules,
which makes them trivially swappable, and the repository is behind an interface, so
moving from the in-memory store to Postgres means writing one class and changing one line
in `deps.py`.

### Notes / trade-offs
- Storage is in-memory: data resets on restart, seeded with five demo subscriptions
  anchored to the reference date so the 7-day window is visible immediately.
- Duplicate service names are rejected (case-insensitive) — one row per service.
- `DELETE` exists for housekeeping and is deliberately separate from pausing.
