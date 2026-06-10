# ADR 0001 — Record architecture decisions

**Status:** Accepted

**Context.** BREWD is a portfolio SaaS that must be finishable solo in ~2 weeks and
clearly explainable in interviews. Decisions need to be traceable.

**Decision.** Record significant architecture decisions as short ADRs in `docs/adr/`.

**Consequences.** Reviewers (and interviewers) can see *why* each choice was made,
not just *what* was built.

---

Planned ADRs:
- 0002 — Single FastAPI monolith over microservices
- 0003 — PostgreSQL Row-Level Security for multi-tenancy
- 0004 — In-process LightGBM churn model over a separate ML service
- 0005 — React + Vite over Next.js
