"""The loyalty engine: turn scans into stamps, and stamps into redeemed rewards.

Public scan/card flows resolve the tenant from the café slug and open their own
RLS-scoped session. Redemption is staff-initiated and reuses the request's
authenticated, tenant-bound session.
"""
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.db import SessionLocal, tenant_session
from app.repositories import customers as customer_repo
from app.repositories import loyalty as loyalty_repo
from app.repositories import tenants as tenant_repo
from app.services.audit import write_audit


class LoyaltyError(Exception):
    pass


class TenantNotFound(LoyaltyError):
    pass


class CustomerNotFound(LoyaltyError):
    pass


class RewardNotAvailable(LoyaltyError):
    pass


def _resolve_tenant_id(slug: str) -> uuid.UUID | None:
    with SessionLocal() as session:
        tenant = tenant_repo.get_tenant_by_slug(session, slug)
        return tenant.id if tenant else None


def _card_state(session: Session, tenant_id: uuid.UUID, customer) -> dict:
    config = tenant_repo.get_loyalty_config(session, tenant_id)
    required = config.stamps_required if config else 0
    stamps = loyalty_repo.balance(session, customer.id)
    return {
        "anon_token": customer.anon_token,
        "stamps": stamps,
        "stamps_required": required,
        "reward_available": required > 0 and stamps >= required,
        "reward_description": config.reward_description if config else "",
    }


def record_scan(slug: str, anon_token: str | None) -> dict:
    tenant_id = _resolve_tenant_id(slug)
    if tenant_id is None:
        raise TenantNotFound

    token = anon_token or str(uuid.uuid4())
    now = datetime.now(UTC)

    with tenant_session(tenant_id) as session:
        customer = customer_repo.get_by_token(session, token)
        if customer is None:
            customer = customer_repo.create(session, tenant_id, token)
            earned = True
        else:
            cooldown = timedelta(seconds=settings.scan_cooldown_seconds)
            earned = customer.last_seen_at is None or (now - customer.last_seen_at) >= cooldown

        if earned:
            loyalty_repo.add_visit(session, tenant_id, customer.id)
            loyalty_repo.add_ledger_entry(session, tenant_id, customer.id, loyalty_repo.EARN, 1)
            customer_repo.touch(session, customer, now)

        return {**_card_state(session, tenant_id, customer), "earned": earned}


def get_card_state(slug: str, anon_token: str) -> dict:
    tenant_id = _resolve_tenant_id(slug)
    if tenant_id is None:
        raise TenantNotFound
    with tenant_session(tenant_id) as session:
        customer = customer_repo.get_by_token(session, anon_token)
        if customer is None:
            raise CustomerNotFound
        return _card_state(session, tenant_id, customer)


def redeem(
    session: Session,
    tenant_id: uuid.UUID,
    anon_token: str,
    actor_user_id: uuid.UUID,
    ip: str | None,
) -> dict:
    customer = customer_repo.get_by_token(session, anon_token)
    if customer is None:
        raise CustomerNotFound

    config = tenant_repo.get_loyalty_config(session, tenant_id)
    required = config.stamps_required if config else 0
    if required <= 0 or loyalty_repo.balance(session, customer.id) < required:
        raise RewardNotAvailable

    # Consume exactly one reward's worth of stamps; any surplus carries over.
    loyalty_repo.add_ledger_entry(session, tenant_id, customer.id, loyalty_repo.REDEEM, -required)
    write_audit(
        session,
        tenant_id=tenant_id,
        actor_user_id=actor_user_id,
        action="reward.redeemed",
        detail={"anon_token": anon_token, "spent": required},
        ip=ip,
    )
    return _card_state(session, tenant_id, customer)
