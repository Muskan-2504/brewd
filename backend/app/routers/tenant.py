"""Tenant configuration endpoints. Reads are available to any authenticated
member; writes are OWNER-only and audited.
"""
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.deps import Principal, get_current_principal, get_db
from app.core.rbac import require_owner
from app.repositories import tenants as tenant_repo
from app.schemas.tenant import LoyaltyConfigResponse, LoyaltyConfigUpdate
from app.services.audit import write_audit
from app.services.qr import qr_png

router = APIRouter()


@router.get("/config", response_model=LoyaltyConfigResponse)
def get_config(
    principal: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> LoyaltyConfigResponse:
    config = tenant_repo.get_loyalty_config(db, principal.tenant_id)
    if config is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No loyalty config")
    return LoyaltyConfigResponse(
        stamps_required=config.stamps_required, reward_description=config.reward_description
    )


@router.put("/config", response_model=LoyaltyConfigResponse)
def update_config(
    body: LoyaltyConfigUpdate,
    request: Request,
    principal: Principal = Depends(require_owner),
    db: Session = Depends(get_db),
) -> LoyaltyConfigResponse:
    config = tenant_repo.get_loyalty_config(db, principal.tenant_id)
    if config is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No loyalty config")
    config.stamps_required = body.stamps_required
    config.reward_description = body.reward_description
    write_audit(
        db,
        tenant_id=principal.tenant_id,
        actor_user_id=principal.user_id,
        action="config.updated",
        detail={"stamps_required": body.stamps_required},
        ip=request.client.host if request.client else None,
    )
    return LoyaltyConfigResponse(
        stamps_required=config.stamps_required, reward_description=config.reward_description
    )


@router.get("/qr")
def cafe_qr(
    principal: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> Response:
    """PNG QR code that points at this café's public scan page."""
    tenant = tenant_repo.get_tenant_by_id(db, principal.tenant_id)
    if tenant is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tenant not found")
    target = f"{settings.app_base_url}/scan/{tenant.slug}"
    return Response(content=qr_png(target), media_type="image/png")
