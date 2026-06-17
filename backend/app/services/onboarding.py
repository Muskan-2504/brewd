"""Café onboarding: create a tenant, its OWNER user, and a default loyalty
config — the only flow that bootstraps a tenant from outside any tenant context.
"""
import re
import uuid

from app.core.db import SessionLocal, tenant_session
from app.core.passwords import hash_password
from app.core.rbac import Role
from app.repositories import tenants as tenant_repo
from app.repositories import users as user_repo
from app.services.audit import write_audit


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "cafe"


def register_owner(
    cafe_name: str, email: str, password: str, ip: str | None
) -> tuple[uuid.UUID, uuid.UUID, str, str]:
    base = slugify(cafe_name)

    # tenants is not RLS-scoped, so resolve a unique slug with a plain session.
    with SessionLocal() as session:
        slug, n = base, 2
        while tenant_repo.get_tenant_by_slug(session, slug) is not None:
            slug, n = f"{base}-{n}", n + 1
        tenant = tenant_repo.create_tenant(session, slug, cafe_name)
        session.commit()
        tenant_id = tenant.id

    # Everything tenant-scoped is created under the new tenant's RLS context.
    with tenant_session(tenant_id) as session:
        user = user_repo.create_user(session, tenant_id, email, hash_password(password), Role.OWNER)
        tenant_repo.create_default_loyalty_config(session, tenant_id)
        write_audit(
            session,
            tenant_id=tenant_id,
            actor_user_id=user.id,
            action="tenant.created",
            detail={"slug": slug},
            ip=ip,
        )
        return user.id, tenant_id, user.role, slug
