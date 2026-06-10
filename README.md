# BREWD ☕

**A privacy-first customer intelligence platform for independent cafés.**

BREWD turns every coffee scan into a data point, and every data point into a decision that
keeps customers coming back — without collecting any personal information by default.

> Status: 🚧 Early scaffold. Built as a complete, deployed, multi-tenant SaaS portfolio project.

---

## What it does

| Persona | Journey |
|---|---|
| **Café owner** | Creates an account → configures a loyalty rule → opens a dashboard with visit analytics and **churn-risk customers**. |
| **Customer** | Scans a QR code → an **anonymous** profile is created → earns stamps → redeems rewards. No app, no sign-up, no PII. |

## Tech stack

| Layer | Technology |
|---|---|
| Backend | **FastAPI** (Python 3.12), SQLAlchemy 2.0, Alembic |
| Frontend | **React + Vite + TypeScript** |
| Database | **PostgreSQL 16** with **Row-Level Security** for tenant isolation |
| ML | **LightGBM** churn prediction, served in-process |
| Auth | JWT (HS256) + bcrypt, role-based access control (OWNER / STAFF) |
| Infra | Docker, GitHub Actions CI, deployed on Railway + Vercel |

## Engineering highlights

- **Multi-tenancy enforced at the database layer** via PostgreSQL Row-Level Security — a forgotten
  `WHERE` clause still cannot leak another café's data.
- **Append-only loyalty ledger and audit log** for tamper-resistance and full traceability.
- **In-process churn model** (LightGBM) with nightly batch rescoring.
- **Security-first**: STRIDE threat model, RBAC, rate limiting, and SAST/dependency/secret
  scanning in CI.

## Repository layout

```
brewd/
├─ backend/      # FastAPI app + ML (clean layered architecture)
├─ frontend/     # React + Vite + TypeScript SPA
├─ docs/         # architecture, security (STRIDE), ADRs
└─ .github/      # CI workflows
```

## Quick start (local)

```bash
# 1. Start Postgres + backend
docker compose up --build

# 2. Backend API + docs
#    http://localhost:8000/health   →  {"status": "ok"}
#    http://localhost:8000/docs     →  interactive OpenAPI docs

# 3. Frontend
cd frontend && npm install && npm run dev
```

## License

MIT — see [LICENSE](LICENSE).
