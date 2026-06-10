# BREWD — STRIDE Threat Model

Trust boundaries analysed:
1. **Customer device → API** (public, unauthenticated scan path)
2. **Owner browser → API** (authenticated, tenant-scoped)

| STRIDE | Threat | Mitigation |
|---|---|---|
| **Spoofing** | Fake scan submissions; stolen owner session | Signed scan tokens; JWT (HS256) with expiry; bcrypt password hashing |
| **Tampering** | Forging/altering stamp counts | Append-only `stamp_ledger` (INSERT only, no UPDATE/DELETE); balance is `SUM(delta)` |
| **Repudiation** | Owner/staff disputes an action | Append-only `audit_log` capturing actor, action, tenant, IP, timestamp |
| **Information disclosure** | Cross-tenant data leak; PII exposure | PostgreSQL Row-Level Security + `SET LOCAL app.tenant_id`; **zero PII** — customers are an opaque anonymous token |
| **Denial of service** | Login brute-force; scan flooding | Per-IP rate limiting on `/auth/login` and `/scan` |
| **Elevation of privilege** | Tenant-id injection; role escalation | `tenant_id` taken only from the verified JWT, never the request body; RBAC (OWNER / STAFF) enforced in the service layer |

> Status: living document — expanded as endpoints are implemented.
