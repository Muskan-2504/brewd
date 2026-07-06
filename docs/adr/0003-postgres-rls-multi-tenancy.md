# ADR 0003 — Multi-tenancy via PostgreSQL Row-Level Security

**Status:** Accepted

**Context.** Tenant isolation could be enforced in the application (a `WHERE
tenant_id = …` on every query), by schema-per-tenant, or in the database with
Row-Level Security. Application-layer filtering fails open: one forgotten clause
leaks another café's data.

**Decision.** Enable **and force** RLS on every tenant-scoped table. The
application connects as a least-privilege `brewd_app` role (`NOSUPERUSER
NOBYPASSRLS`) so the policy actually binds it — a superuser would bypass RLS even
with FORCE. Each request opens a transaction that runs
`set_config('app.tenant_id', …, true)`; the policy restricts reads (`USING`) and
writes (`WITH CHECK`) to that tenant. Migrations run as a separate privileged
admin role.

**Consequences.**
- Defence in depth: a query that forgets its tenant filter still cannot cross
  tenants. An automated test proves cross-tenant reads and writes are blocked.
- Every request must establish tenant context — handled once in the `get_db`
  dependency.
- Trade-off: RLS predicates add a small per-query cost, negligible at this scale.
