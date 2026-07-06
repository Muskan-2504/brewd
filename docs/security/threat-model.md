# BREWD — STRIDE Threat Model

Trust boundaries analysed:
1. **Customer device → API** — public, unauthenticated scan path (tenant from the café slug).
2. **Owner/staff browser → API** — authenticated, tenant-scoped.

`✅` = implemented and covered by tests · `▹` = planned hardening.

| STRIDE | Threat | Mitigation | |
|---|---|---|:--:|
| **Spoofing** | Stolen owner session | JWT (HS256) with expiry; bcrypt password hashing | ✅ |
| | Fake / flooded scans | Per-IP rate limit on `/scan`; scan **cooldown** so repeat scans earn no stamp | ✅ |
| | QR cloning | HMAC-signed, short-TTL QR tokens | ▹ |
| **Tampering** | Forging / editing stamp counts | Append-only `stamp_ledger` (INSERT only); balance is `SUM(delta)`, never stored | ✅ |
| **Repudiation** | Owner/staff disputes an action | Append-only `audit_log`: actor, action, tenant, validated IP, timestamp | ✅ |
| **Information disclosure** | Cross-tenant data leak | PostgreSQL **RLS + FORCE**; app connects as a least-privilege `NOSUPERUSER NOBYPASSRLS` role; proven by an isolation test | ✅ |
| | PII exposure | **Zero PII** — customers are an opaque anonymous token | ✅ |
| **Denial of service** | Login brute-force | Per-IP rate limit on `/auth/login` (429 when flooded) | ✅ |
| | Distributed floods | Rate limiter is in-memory / per-instance; a Redis token bucket at multi-instance scale | ▹ |
| **Elevation of privilege** | Tenant-id injection | `tenant_id` is read only from the verified JWT, never the request body | ✅ |
| | Role escalation | RBAC (OWNER / STAFF); owner-only config writes | ✅ |

## Transport & platform controls

- **Security headers** on every response: `Content-Security-Policy`, `Strict-Transport-Security`,
  `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy` — ✅
- **Separation of duties**: migrations run as a privileged admin role; the app runs as the
  least-privilege `brewd_app` role — ✅
- **CI security gates**: Bandit (SAST), `pip-audit`, Gitleaks — ✅; OWASP ZAP baseline — ▹

> Living document — updated as endpoints and controls are implemented.
