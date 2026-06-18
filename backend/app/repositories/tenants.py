"""Data access for tenants and their loyalty configuration."""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import LoyaltyConfig, Tenant


def get_tenant_by_slug(session: Session, slug: str) -> Tenant | None:
    return session.execute(select(Tenant).where(Tenant.slug == slug)).scalar_one_or_none()


def get_tenant_by_id(session: Session, tenant_id: uuid.UUID) -> Tenant | None:
    return session.get(Tenant, tenant_id)


def create_tenant(session: Session, slug: str, name: str) -> Tenant:
    tenant = Tenant(slug=slug, name=name)
    session.add(tenant)
    session.flush()
    return tenant


def get_loyalty_config(session: Session, tenant_id: uuid.UUID) -> LoyaltyConfig | None:
    return session.execute(
        select(LoyaltyConfig).where(LoyaltyConfig.tenant_id == tenant_id)
    ).scalar_one_or_none()


def create_default_loyalty_config(session: Session, tenant_id: uuid.UUID) -> LoyaltyConfig:
    config = LoyaltyConfig(tenant_id=tenant_id)
    session.add(config)
    session.flush()
    return config
