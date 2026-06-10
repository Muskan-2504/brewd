# BREWD — Architecture

A deliberately simple, finishable, **publicly deployed** multi-tenant SaaS:
a single FastAPI backend (with the churn model in-process), a React SPA, and one
PostgreSQL database. No microservices, no event bus, no message queue — the
architecture is matched to the actual load (a few independent cafés).

```mermaid
flowchart TD
    subgraph Client["React + Vite SPA (Vercel)"]
      C1["Customer: QR landing, stamp card, reward"]
      C2["Owner: dashboard, churn list, config"]
    end
    subgraph Backend["FastAPI monolith (Railway)"]
      MW["Auth + tenant context (SET LOCAL app.tenant_id) + rate limit"]
      R["routers -> services -> repositories"]
      ML["Churn module: LightGBM .joblib + nightly rescoring"]
    end
    PG[("PostgreSQL — Row-Level Security, append-only ledger + audit_log")]
    C1 --> MW
    C2 --> MW
    MW --> R --> PG
    R --> ML --> PG
```

## Key decisions

| Decision | Rationale |
|---|---|
| **FastAPI monolith** | One language end-to-end on the backend; ML lives in-process; fully runnable with `docker compose up`. |
| **React + Vite (not Next.js)** | The backend owns the JSON API, so Next.js SSR/server-actions would be unused. Vite is simpler to build, deploy, and explain. |
| **Postgres Row-Level Security** | Tenant isolation enforced at the database layer — a forgotten `WHERE` clause cannot leak another café's data. |
| **In-process LightGBM** | A single café scores in milliseconds; a separate ML service would add a network hop and a second deployable to solve a load problem that does not exist. |
| **HS256 JWT** | Correct for a single issuer/verifier. RS256, MFA, and refresh-token rotation were intentionally left out — judgment, not gold-plating. |

See [security/threat-model.md](security/threat-model.md) for the STRIDE model.
