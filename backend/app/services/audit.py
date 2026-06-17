"""Append-only audit logging."""
import ipaddress
import uuid

from sqlalchemy.orm import Session

from app.models import AuditLog


def _valid_ip(ip: str | None) -> str | None:
    """Return the IP only if it parses; the column is INET, so junk (e.g. the
    test client's 'testclient' host) must become NULL rather than error."""
    if not ip:
        return None
    try:
        ipaddress.ip_address(ip)
    except ValueError:
        return None
    return ip


def write_audit(
    session: Session,
    *,
    tenant_id: uuid.UUID,
    action: str,
    actor_user_id: uuid.UUID | None = None,
    detail: dict | None = None,
    ip: str | None = None,
) -> None:
    session.add(
        AuditLog(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            action=action,
            detail=detail,
            ip=_valid_ip(ip),
        )
    )
    session.flush()
