"""Data access for visits and the append-only stamp ledger.

The ledger is insert-only; a customer's stamp balance is always derived as
``SUM(delta)`` rather than stored, so it can never drift from its history.
"""
import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import StampLedger, Visit

EARN = "EARN"
REDEEM = "REDEEM"


def add_visit(session: Session, tenant_id: uuid.UUID, customer_id: uuid.UUID) -> None:
    session.add(Visit(tenant_id=tenant_id, customer_id=customer_id))
    session.flush()


def add_ledger_entry(
    session: Session, tenant_id: uuid.UUID, customer_id: uuid.UUID, entry_type: str, delta: int
) -> None:
    session.add(
        StampLedger(
            tenant_id=tenant_id, customer_id=customer_id, entry_type=entry_type, delta=delta
        )
    )
    session.flush()


def balance(session: Session, customer_id: uuid.UUID) -> int:
    total = session.execute(
        select(func.coalesce(func.sum(StampLedger.delta), 0)).where(
            StampLedger.customer_id == customer_id
        )
    ).scalar_one()
    return int(total)
