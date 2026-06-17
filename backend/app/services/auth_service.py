"""Authentication: resolve the tenant, then verify credentials under its RLS
context. Failures are deliberately indistinguishable (no tenant/user/password
oracle).
"""
import uuid

from app.core.db import SessionLocal, tenant_session
from app.core.passwords import verify_password
from app.repositories import tenants as tenant_repo
from app.repositories import users as user_repo
from app.services.audit import write_audit


class AuthError(Exception):
    """Raised on any authentication failure."""


def authenticate(
    cafe_slug: str, email: str, password: str, ip: str | None
) -> tuple[uuid.UUID, uuid.UUID, str]:
    with SessionLocal() as session:
        tenant = tenant_repo.get_tenant_by_slug(session, cafe_slug)
        tenant_id = tenant.id if tenant else None

    if tenant_id is None:
        raise AuthError

    with tenant_session(tenant_id) as session:
        user = user_repo.get_user_by_email(session, email)
        if user is None or not verify_password(password, user.password_hash):
            raise AuthError
        write_audit(
            session, tenant_id=tenant_id, actor_user_id=user.id, action="user.login", ip=ip
        )
        return user.id, tenant_id, user.role
