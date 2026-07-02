"""In-process churn scoring.

Computes features for each customer and writes a 0-1 churn score + band back to
the customer row. numpy and the model are imported lazily so importing this
module (e.g. from the dashboard router) does not require the ML dependencies.
"""
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.db import SessionLocal, tenant_session
from app.ml.features import build_features
from app.models import Customer, Tenant

HIGH_THRESHOLD = 0.7
MEDIUM_THRESHOLD = 0.4


def band(score: float) -> str:
    if score >= HIGH_THRESHOLD:
        return "high"
    if score >= MEDIUM_THRESHOLD:
        return "medium"
    return "low"


def score_tenant(session: Session) -> int:
    """Score every customer visible in this (tenant-scoped) session."""
    customers = session.execute(select(Customer)).scalars().all()
    if not customers:
        return 0

    import numpy as np

    from app.ml.model import load_model

    model = load_model()
    now = datetime.now(UTC)
    matrix = np.array(
        [build_features(now, c.first_seen_at, c.last_seen_at, c.total_visits) for c in customers],
        dtype=float,
    )
    probs = model.predict(matrix)
    for customer, prob in zip(customers, probs, strict=True):
        customer.churn_score = float(prob)
        customer.churn_band = band(float(prob))
    session.flush()
    return len(customers)


def score_all_tenants() -> int:
    """Nightly batch entry point: score every tenant under its own RLS context."""
    with SessionLocal() as session:
        tenant_ids = session.execute(select(Tenant.id)).scalars().all()
    total = 0
    for tenant_id in tenant_ids:
        with tenant_session(tenant_id) as session:
            total += score_tenant(session)
    return total
