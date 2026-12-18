"""Staff management: the café OWNER adds, lists and removes STAFF accounts and
can set a new password for one. Every write is audited. Staff log in with the
café slug, like the owner.
"""
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.deps import Principal, get_db
from app.core.passwords import hash_password
from app.core.rbac import Role, require_owner
from app.models import User
from app.repositories import users as user_repo
from app.schemas.staff import PasswordReset, StaffCreate, StaffMember
from app.services.audit import write_audit

router = APIRouter()


def _ip(request: Request) -> str | None:
    return request.client.host if request.client else None


def _member(user: User) -> StaffMember:
    return StaffMember(id=user.id, email=user.email, role=user.role, created_at=user.created_at)


def _staff_or_404(db: Session, user_id: uuid.UUID) -> User:
    """Only STAFF accounts are managed here; the owner account is not."""
    user = user_repo.get_user(db, user_id)
    if user is None or user.role != Role.STAFF:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Staff member not found")
    return user


@router.get("", response_model=list[StaffMember])
def list_staff(
    principal: Principal = Depends(require_owner),
    db: Session = Depends(get_db),
) -> list[StaffMember]:
    return [_member(u) for u in user_repo.list_users(db)]


@router.post("", response_model=StaffMember, status_code=status.HTTP_201_CREATED)
def add_staff(
    body: StaffCreate,
    request: Request,
    principal: Principal = Depends(require_owner),
    db: Session = Depends(get_db),
) -> StaffMember:
    if user_repo.get_user_by_email(db, body.email) is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already in use at this café")
    user = user_repo.create_user(
        db, principal.tenant_id, body.email, hash_password(body.password), Role.STAFF
    )
    db.refresh(user)
    write_audit(
        db,
        tenant_id=principal.tenant_id,
        actor_user_id=principal.user_id,
        action="staff.added",
        detail={"user_id": str(user.id)},
        ip=_ip(request),
    )
    return _member(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_staff(
    user_id: uuid.UUID,
    request: Request,
    principal: Principal = Depends(require_owner),
    db: Session = Depends(get_db),
) -> Response:
    user = _staff_or_404(db, user_id)
    user_repo.delete_user(db, user)
    write_audit(
        db,
        tenant_id=principal.tenant_id,
        actor_user_id=principal.user_id,
        action="staff.removed",
        detail={"user_id": str(user_id)},
        ip=_ip(request),
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{user_id}/password", status_code=status.HTTP_204_NO_CONTENT)
def reset_staff_password(
    user_id: uuid.UUID,
    body: PasswordReset,
    request: Request,
    principal: Principal = Depends(require_owner),
    db: Session = Depends(get_db),
) -> Response:
    user = _staff_or_404(db, user_id)
    user.password_hash = hash_password(body.new_password)
    write_audit(
        db,
        tenant_id=principal.tenant_id,
        actor_user_id=principal.user_id,
        action="staff.password_reset",
        detail={"user_id": str(user_id)},
        ip=_ip(request),
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
