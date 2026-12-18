"""FastAPI dependencies: the authenticated principal and a request-scoped,
tenant-bound database session.
"""
import uuid
from collections.abc import Iterator
from dataclasses import dataclass

import jwt
from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import tenant_session
from app.core.tokens import decode_access_token


@dataclass
class Principal:
    user_id: uuid.UUID
    tenant_id: uuid.UUID
    role: str


def get_current_principal(authorization: str | None = Header(default=None)) -> Principal:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_access_token(token)
    except jwt.InvalidTokenError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token") from None
    try:
        return Principal(
            user_id=uuid.UUID(payload["sub"]),
            tenant_id=uuid.UUID(payload["tid"]),
            role=payload["role"],
        )
    except (KeyError, ValueError):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Malformed token") from None


def get_db(principal: Principal = Depends(get_current_principal)) -> Iterator[Session]:
    """Yield a DB session bound to the caller's tenant (RLS context set).

    Also checks the token's user still exists in that tenant, so a removed
    staff member loses access at once instead of when their token expires.
    """
    from app.models import User  # local import: models import nothing from here

    with tenant_session(principal.tenant_id) as session:
        if session.get(User, principal.user_id) is None:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Account no longer active")
        yield session
