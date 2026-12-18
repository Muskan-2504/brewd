"""BREWD API entrypoint.

Clean layered architecture:
    routers  ->  services  ->  repositories  ->  database
Tenant isolation is enforced at the database layer via PostgreSQL Row-Level
Security; every request runs inside a transaction that sets `app.tenant_id`.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.middleware import SecurityHeadersMiddleware
from app.routers import auth, dashboard, loyalty, scan, staff, tenant


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Start the nightly churn-scoring scheduler while the app is running.

    Imports are lazy so the app starts even without the ML extras installed,
    and the whole job is gated behind a setting for serverless deploys.
    """
    scheduler = None
    if settings.enable_scheduler:
        from apscheduler.schedulers.background import BackgroundScheduler

        from app.ml.score import score_all_tenants

        scheduler = BackgroundScheduler()
        scheduler.add_job(score_all_tenants, "cron", hour=3, id="nightly_churn_scoring")
        scheduler.start()
    try:
        yield
    finally:
        if scheduler is not None:
            scheduler.shutdown(wait=False)


app = FastAPI(
    title="BREWD API",
    description="Privacy-first customer intelligence platform for independent cafes.",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS: the React SPA (Vercel / localhost) calls this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(SecurityHeadersMiddleware)


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    """Liveness probe used by Docker, CI, and the hosting platform."""
    return {"status": "ok", "service": "brewd-api"}


app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(scan.router, prefix="/scan", tags=["scan"])
app.include_router(loyalty.router, prefix="/loyalty", tags=["loyalty"])
app.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
app.include_router(tenant.router, prefix="/tenant", tags=["tenant"])
app.include_router(staff.router, prefix="/tenant/staff", tags=["staff"])
