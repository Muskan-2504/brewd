"""Data access for users. All queries run inside a tenant-scoped session, so
RLS restricts them to the current tenant automatically.
"""
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User


def get_user_by_email(session: Session, email: str) -> User | None:
    return session.execute(select(User).where(User.email == email)).scalar_one_or_none()


def create_user(
    session: Session, tenant_id: uuid.UUID, email: str, password_hash: str, role: str
) -> User:
    user = User(tenant_id=tenant_id, email=email, password_hash=password_hash, role=role)
    session.add(user)
    session.flush()
    return user
