# Deploying BREWD

Three pieces go live: the **API** (FastAPI container), the **SPA** (static React
build), and **Postgres** (Supabase). The container port is host-portable
(`$PORT`), so the API runs on Railway, Render, or Fly unchanged — pick one when
you're ready. This guide is host-agnostic with per-host notes.

Artifacts already in the repo: [`backend/Dockerfile`](../backend/Dockerfile),
[`backend/.env.production.example`](../backend/.env.production.example),
[`frontend/vercel.json`](../frontend/vercel.json), and an optional
[`render.yaml`](../render.yaml) blueprint.

---

## 1. Postgres on Supabase

1. Create a project at supabase.com. Save the database password.
2. Open **Connect** (top bar). You'll see connection strings. Use the
   **Session pooler** (or **Direct**) connection — not the transaction pooler —
   and append `?sslmode=require`. Convert the scheme to `postgresql+psycopg://`.
3. BREWD uses **two roles** (separation of duties):
   - `DATABASE_ADMIN_URL` → the `postgres` role, used only for migrations.
   - `DATABASE_URL` → the least-privilege `brewd_app` role, used by the app.
     Migration `0003` creates it.

## 2. Run migrations (once)

From your machine, pointed at Supabase, using the **admin** URL:

```bash
cd backend
DATABASE_ADMIN_URL="postgresql+psycopg://postgres:<pw>@<host>:5432/postgres?sslmode=require" \
  .venv/Scripts/python.exe -m alembic upgrade head
```

This creates the schema, the RLS policies, and the `brewd_app` role. Then give
`brewd_app` a real password and use it in `DATABASE_URL`:

```sql
ALTER ROLE brewd_app PASSWORD '<strong-password>';
```

> **Verify isolation in prod** (the security centrepiece): with the DB reachable,
> run `pytest tests/test_rls_isolation.py` against a throwaway schema, or do a
> manual two-tenant check, to confirm RLS still blocks cross-tenant reads on
> Supabase. Do this before pointing real traffic at it.

## 3. Deploy the API

Set the environment from [`.env.production.example`](../backend/.env.production.example):

| Var | Value |
|---|---|
| `DATABASE_URL` | `brewd_app` Supabase connection (`sslmode=require`) |
| `DATABASE_ADMIN_URL` | `postgres` connection (kept for migrations) |
| `JWT_SECRET` | 32+ bytes — `python -c "import secrets;print(secrets.token_urlsafe(48))"` |
| `CORS_ORIGINS_RAW` | your SPA URL |
| `APP_BASE_URL` | your SPA URL (QR codes point here) |
| `ENABLE_SCHEDULER` | `true` for a single always-on instance; `false` if it scales to zero / runs many instances |
| `RATE_LIMIT_ENABLED` | `true` |
| `ENVIRONMENT` | `production` |

**Per host:**
- **Railway** — New Project → Deploy from repo → set root to `backend` (uses the
  Dockerfile). Add the env vars. Railway injects `$PORT`.
- **Render** — New → Blueprint → point at [`render.yaml`](../render.yaml); fill the
  `sync:false` vars.
- **Fly** — `fly launch --dockerfile backend/Dockerfile`, then `fly secrets set …`.

## 4. Deploy the SPA (Vercel)

1. Import the repo → set **Root Directory** to `frontend` (framework auto-detects
   as Vite).
2. Build command `npm run build`, output `dist`.
3. Env var **`VITE_API_URL`** = your deployed API URL (baked in at build time).
4. [`vercel.json`](../frontend/vercel.json) already rewrites all routes to
   `index.html` so client-side routing works.

## 5. Wire the two together

After the SPA has a URL, set the API's `CORS_ORIGINS_RAW` and `APP_BASE_URL` to
it and redeploy the API. (Chicken-and-egg is fine: deploy API → deploy SPA with
`VITE_API_URL` → update API CORS.)

## 6. Smoke test

- `GET /health` → `{"status":"ok"}`; open `/docs`.
- Register a café, open the dashboard, print the QR (`/tenant/qr`), scan it on a
  phone, confirm a stamp, then **Re-score** to see churn bands.

---

## Gotchas

- **Supabase SSL** is required — keep `?sslmode=require` on both URLs.
- **Pooler vs direct / IPv4:** the free-tier *direct* endpoint is IPv6-only; if
  your host lacks IPv6 egress, use the **Session pooler** endpoint. Avoid the
  *transaction* pooler — our per-request `set_config` wants session/transaction
  semantics.
- **Custom role connections:** if connecting as `brewd_app` is blocked, connect
  as `postgres` **only after** confirming it lacks `BYPASSRLS` (else RLS is
  skipped) — then rely on `FORCE ROW LEVEL SECURITY`. Re-run the isolation check.
- **Scheduler:** more than one instance would run the nightly job N times — set
  `ENABLE_SCHEDULER=false` on all but one, or move scoring to a cron/one-off.
- **JWT secret** under 32 bytes triggers a warning and weakens tokens — use the
  generator above.

## Optional: DAST after go-live

Run an OWASP ZAP baseline scan against the live API and commit the report to
`docs/security/` — the one control currently marked planned in the threat model.
