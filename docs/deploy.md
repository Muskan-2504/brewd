# Deploying BREWD

Three pieces go live, all on free tiers:

| Piece | Where | From |
|---|---|---|
| Postgres | **Supabase** | — |
| API (FastAPI, Docker) | **Render** web service `brewd-api` | [`backend/Dockerfile`](../backend/Dockerfile) |
| SPA (React, static) | **Render** static site `brewd-web` | `frontend/` |

[`render.yaml`](../render.yaml) defines both Render services, so one **Blueprint** creates them.
The API container migrates the database itself on start-up ([`app/prestart.py`](../backend/app/prestart.py)),
so nothing has to be run from your own machine.

---

## 1. Supabase: create the database

1. Create a project at supabase.com. Choose a **database password** and keep it.
2. Pick a second password for the app role, `brewd_app` (letters and digits only is easiest).
3. Open **Connect** → **Session pooler** and copy the connection string. It looks like
   `postgresql://postgres.<project-ref>:[YOUR-PASSWORD]@aws-0-<region>.pooler.supabase.com:5432/postgres`.

From it, build the two URLs Render needs (change the scheme to `postgresql+psycopg://` and add `?sslmode=require`):

```
DATABASE_ADMIN_URL=postgresql+psycopg://postgres.<project-ref>:<database-password>@aws-0-<region>.pooler.supabase.com:5432/postgres?sslmode=require
DATABASE_URL=postgresql+psycopg://brewd_app.<project-ref>:<brewd_app-password>@aws-0-<region>.pooler.supabase.com:5432/postgres?sslmode=require
```

If a password has symbols, URL-encode them (`@` → `%40`, `%` → `%25`, `#` → `%23`).

> **Why two roles:** migrations run as `postgres`; the app runs as `brewd_app`, which can't bypass
> Row-Level Security. On start-up the API creates `brewd_app` (first deploy only) and sets its
> password to whatever is in `DATABASE_URL`.

## 2. Render: create both services

1. render.com → **New** → **Blueprint** → connect this GitHub repo. Render reads `render.yaml`.
2. It asks for the values marked `sync: false`. Render URLs are `https://<service-name>.onrender.com`,
   so use these unless Render tells you a name is taken:

   | Variable | Value |
   |---|---|
   | `DATABASE_URL` | from step 1 |
   | `DATABASE_ADMIN_URL` | from step 1 |
   | `CORS_ORIGINS_RAW` | `https://brewd-web.onrender.com` |
   | `APP_BASE_URL` | `https://brewd-web.onrender.com` |
   | `VITE_API_URL` | `https://brewd-api.onrender.com` |

   `JWT_SECRET` is generated for you.
3. **Apply**. The first API build takes a few minutes. In the `brewd-api` logs, look for
   `prestart: migrations at head` and `prestart: brewd_app password set from DATABASE_URL`.

If Render gave a service a different URL, update the variables above to match and redeploy
(`VITE_API_URL` is baked into the SPA at build time, so the static site needs a redeploy too).

## 3. Smoke test

1. `https://brewd-api.onrender.com/health` → `{"status":"ok",...}`; `/docs` shows the API.
2. Open `https://brewd-web.onrender.com`, **Create café**, and land on the dashboard.
3. Scan the dashboard's QR code with a phone and confirm a stamp appears.
4. Add a staff member, log in as them in a private window, then click **Re-score**.

**Check tenant isolation in production:** create a second café and confirm its dashboard shows
none of the first café's customers.

---

## Notes and gotchas

- **Free Render services sleep** after ~15 minutes idle; the first request then takes ~30–60 s.
  That's also why `ENABLE_SCHEDULER=false`: the nightly churn job can't run on a sleeping
  instance, so use **Re-score** on the dashboard. On an always-on plan, set it to `true`.
- **Use the Session pooler**, not Direct (IPv6-only on Supabase's free tier, and Render has no
  IPv6 egress) and not the Transaction pooler (port 6543), which breaks the per-transaction
  tenant setting that RLS relies on.
- **`brewd_app` can't connect through the pooler?** Check the user name is `brewd_app.<project-ref>`.
  As a last resort you can run the app as `postgres`, but only after confirming in Supabase that it
  lacks `BYPASSRLS`; otherwise RLS is skipped. Re-run the isolation check afterwards.
- **More than one API instance:** set `RUN_MIGRATIONS=false` on all but one (or run
  `python -m app.prestart` once as a release step), and `ENABLE_SCHEDULER=true` on at most one.
- **Other hosts:** the API image is host-portable (`$PORT`). Railway: root `backend`, same env vars.
  Fly: `fly launch --dockerfile backend/Dockerfile`. The SPA also deploys to Vercel
  ([`frontend/vercel.json`](../frontend/vercel.json)): root `frontend`, env `VITE_API_URL`.

## Optional: DAST after go-live

Run an OWASP ZAP baseline scan against the live API and commit the report to
`docs/security/`, the one control still marked planned in the threat model.
