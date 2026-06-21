"""BREWD API entrypoint.

Clean layered architecture:
    routers  ->  services  ->  repositories  ->  database
Tenant isolation is enforced at the database layer via PostgreSQL Row-Level
Security; every request runs inside a transaction that sets `app.tenant_id`.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import auth, dashboard, loyalty, scan, tenant

app = FastAPI(
    title="BREWD API",
    description="Privacy-first customer intelligence platform for independent cafes.",
    version="0.1.0",
)

# CORS: the React SPA (Vercel / localhost) calls this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    """Liveness probe used by Docker, CI, and the hosting platform."""
    return {"status": "ok", "service": "brewd-api"}


app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(scan.router, prefix="/scan", tags=["scan"])
app.include_router(loyalty.router, prefix="/loyalty", tags=["loyalty"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
app.include_router(tenant.router, prefix="/tenant", tags=["tenant"])
