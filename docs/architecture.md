# BREWD — Architecture

A deliberately simple, finishable multi-tenant SaaS: a single FastAPI backend
(with the churn model in-process), a React SPA, and one PostgreSQL database. No
microservices, no event bus, no message queue — the architecture is matched to
the actual load (a few independent cafés). See the [ADRs](adr/) for the reasoning
behind each choice.

```mermaid
flowchart TD
    subgraph Client["React + Vite SPA"]
      C1["Customer: /scan/:slug — stamp card"]
      C2["Owner: login, dashboard, churn, config, QR"]
    end

    subgraph API["FastAPI monolith  (routers → services → repositories)"]
      MW["Middleware: CORS · security headers · per-IP rate limit"]
      AUTH["/auth  — JWT (HS256) + bcrypt + RBAC"]
      SCAN["/scan  — anonymous customer, append-only ledger, cooldown"]
      LOY["/loyalty — staff redemption (audited)"]
      DASH["/dashboard — analytics + churn (rescore)"]
      TEN["/tenant — loyalty config, QR"]
      ML["Churn: LightGBM .joblib, in-process, nightly APScheduler"]
    end

    PG[("PostgreSQL — RLS + FORCE per tenant\napp role = brewd_app (NOSUPERUSER)\nappend-only ledger + audit_log")]

    C1 --> MW
    C2 --> MW
    MW --> AUTH & SCAN & LOY & DASH & TEN
    AUTH & SCAN & LOY & DASH & TEN --> PG
    DASH --> ML --> PG
```

Every authenticated request opens a transaction bound to the caller's tenant
(`set_config('app.tenant_id', …)`), so RLS scopes every query automatically.

## Key decisions (see ADRs)

| Decision | Rationale | ADR |
|---|---|---|
| FastAPI monolith, no microservices | Matched to real load; runs with one `docker compose up` | [0002](adr/0002-monolith-over-microservices.md) |
| Postgres RLS + least-privilege role | DB-enforced isolation; a forgotten `WHERE` can't leak data | [0003](adr/0003-postgres-rls-multi-tenancy.md) |
| In-process LightGBM churn | No network hop, one deployable; lazy-imported | [0004](adr/0004-in-process-ml.md) |
| React + Vite, not Next.js | Backend owns the API; SSR would be unused | [0005](adr/0005-react-vite-over-nextjs.md) |
| HS256 JWT (no MFA / refresh rotation) | Correct for a single issuer; judgment, not gold-plating | — |

See [security/threat-model.md](security/threat-model.md) for the STRIDE model.
