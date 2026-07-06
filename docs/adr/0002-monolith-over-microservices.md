# ADR 0002 — A single FastAPI monolith, not microservices

**Status:** Accepted

**Context.** The original concept proposed eight backend services plus an event
bus (Kafka/Redis Streams). The real workload is a handful of independent cafés —
a few hundred scans per day each.

**Decision.** Build one FastAPI application with clean internal layering
(`routers → services → repositories → database`) and run the churn model
in-process. No message bus, no inter-service calls.

**Consequences.**
- The whole system runs with `docker compose up`; one artifact to deploy.
- Module boundaries (each router/service) are clean seams to extract into
  separate services *if* load ever demands it.
- Trade-off: no independent per-service scaling — deliberately deferred, since
  matching architecture to actual load is the point.
