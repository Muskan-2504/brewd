# BREWD ☕

**A privacy-first customer intelligence platform for independent cafés.**

BREWD turns every coffee scan into a data point, and every data point into a decision that
keeps customers coming back — without collecting any personal information by default.

> **Status:** end-to-end product, fully tested (48 backend tests + typed frontend build),
> green in CI. Public deployment is the final step.

---

## What it does

| Persona | Journey |
|---|---|
| **Café owner** | Registers a café → configures a loyalty rule → opens a dashboard with visit analytics, a busy-times heatmap, and a **churn-risk traffic-light list** (ML) → adds staff accounts. |
| **Staff** | Logs in with the café slug → sees the dashboard and redeems rewards; cannot change the loyalty rule or manage staff. |
| **Customer** | Scans a QR code → an **anonymous** profile is created → earns stamps → redeems a reward. No app, no sign-up, no PII. |

## Tech stack

| Layer | Technology |
|---|---|
| Backend | **FastAPI** (Python 3.12), SQLAlchemy 2.0, Alembic |
| Frontend | **React + Vite + TypeScript**, Recharts |
| Database | **PostgreSQL 16** with **Row-Level Security** for tenant isolation |
| ML | **LightGBM** churn scoring, trained offline, served in-process |
| Auth | JWT (HS256) + bcrypt, role-based access control (OWNER / STAFF), owner-managed staff accounts |
| Infra | Docker, GitHub Actions CI (tests + SAST/deps/secret scans); deploy target Render (API + SPA) + Supabase Postgres |

## Engineering highlights

- **Tenant isolation at the database layer** — PostgreSQL RLS *with FORCE*, and the app connects
  as a least-privilege `NOSUPERUSER NOBYPASSRLS` role so the policy actually binds it. A forgotten
  `WHERE` clause still can't leak another café's data — [proven by a test](backend/tests/test_rls_isolation.py).
- **Append-only** loyalty ledger and audit log — stamp balance is `SUM(delta)`, never a stored
  counter that can drift; every privileged action is recorded.
- **In-process LightGBM churn model** — lazy-loaded, nightly re-scoring via APScheduler, plus
  on-demand re-score from the dashboard.
- **Security-first** — STRIDE threat model, RBAC, per-IP rate limiting, security headers, and
  Bandit / pip-audit / Gitleaks in CI.
- **Instant revocation** — removing a staff member cuts off their session on the next request,
  not when their token expires: every tenant-scoped request confirms the account still exists.
- **Idempotent scans without extra infrastructure** — a repeat scan inside a cooldown window earns
  no stamp, using only Postgres and the existing `last_seen_at`.

## API surface

| Area | Endpoints |
|---|---|
| Auth | `POST /auth/register` · `POST /auth/login` · `GET /auth/me` · `POST /auth/change-password` |
| Loyalty | `POST /scan/{slug}` · `GET /scan/{slug}/card` · `POST /loyalty/redeem` |
| Tenant | `GET/PUT /tenant/config` · `GET /tenant/qr` |
| Staff (owner only) | `GET/POST /tenant/staff` · `DELETE /tenant/staff/{id}` · `POST /tenant/staff/{id}/password` |
| Dashboard | `GET /dashboard/summary` · `/visits` · `/heatmap` · `/churn` · `POST /dashboard/rescore` |

Interactive OpenAPI docs at `/docs`.

## Repository layout

```
brewd/
├─ backend/      # FastAPI app + ML (routers → services → repositories)
├─ frontend/     # React + Vite + TypeScript SPA
├─ docs/         # architecture, security (STRIDE), ADRs
└─ .github/      # CI workflows
```

## Quick start (local)

```bash
# 1. Start Postgres (published on host port 5433 to avoid clashing a local PG)
docker compose up -d db

# 2. Backend
cd backend
python -m venv .venv && .venv/Scripts/activate      # (bash: source .venv/bin/activate)
pip install -e ".[ml,dev]"
cp .env.example .env                                 # points at localhost:5433
alembic upgrade head
uvicorn app.main:app --reload                        # http://localhost:8000/docs

# 3. Frontend
cd ../frontend && npm install && npm run dev         # http://localhost:5173
```

The churn model (`backend/app/ml/model.joblib`) is committed; retrain any time with
`python -m app.ml.train`.

## Running the tests

```bash
docker compose up -d db
cd backend && pip install -e ".[ml,dev]" && pytest       # 48 tests against real Postgres
```

Tests run against a real PostgreSQL instance because Row-Level Security cannot be exercised on
SQLite; CI uses a Postgres service container.

## Design decisions

Recorded as [ADRs](docs/adr/): monolith over microservices, Postgres RLS for multi-tenancy,
in-process ML, and React + Vite over Next.js. Full [architecture](docs/architecture.md) and
[STRIDE threat model](docs/security/threat-model.md).

## Deployment

Docker API + static SPA on **Render** (one blueprint, [`render.yaml`](render.yaml)) and
**Supabase** Postgres. The API image is host-portable, so Railway or Fly work too, and the SPA
also deploys to Vercel ([`vercel.json`](frontend/vercel.json)). Step-by-step guide:
[docs/deploy.md](docs/deploy.md). The API container runs migrations on start-up, so a deploy needs
no commands from your machine.

## License

MIT — see [LICENSE](LICENSE).
