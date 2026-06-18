"""Data access for anonymous customers (identified only by an opaque token)."""
import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Customer


def get_by_token(session: Session, anon_token: str) -> Customer | None:
    return session.execute(
        select(Customer).where(Customer.anon_token == anon_token)
    ).scalar_one_or_none()


def create(session: Session, tenant_id: uuid.UUID, anon_token: str) -> Customer:
    customer = Customer(tenant_id=tenant_id, anon_token=anon_token)
    session.add(customer)
    session.flush()
    return customer


def touch(session: Session, customer: Customer, now: datetime) -> None:
    """Record a counted visit: bump last_seen_at and the denormalised counter."""
    customer.last_seen_at = now
    customer.total_visits = (customer.total_visits or 0) + 1
    session.flush()
