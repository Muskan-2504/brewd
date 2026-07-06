# ADR 0005 — React + Vite, not Next.js

**Status:** Accepted

**Context.** FastAPI owns the JSON API, so the frontend is a pure client. Next.js
would run either as a glorified static host or duplicate backend concerns.

**Decision.** Build the customer scan PWA and owner dashboard as a single React +
Vite + TypeScript SPA.

**Consequences.**
- Next's SSR, server actions, and API routes would go unused; Vite is faster to
  build, deploy, and explain.
- The customer scan page sits behind a QR token — no SEO requirement, so SSR
  buys nothing.
- Trade-off: no server-side rendering; acceptable for this product.
