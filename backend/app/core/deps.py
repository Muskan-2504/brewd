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
    """Yield a DB session bound to the caller's tenant (RLS context set)."""
    with tenant_session(principal.tenant_id) as session:
        yield session
