"""Staff-facing reward redemption (authenticated, tenant-scoped, audited)."""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.deps import Principal, get_current_principal, get_db
from app.schemas.loyalty import CardState, RedeemRequest
from app.services import loyalty as loyalty_service

router = APIRouter()


@router.post("/redeem", response_model=CardState)
def redeem(
    body: RedeemRequest,
    request: Request,
    principal: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
) -> CardState:
    try:
        state = loyalty_service.redeem(
            db,
            principal.tenant_id,
            body.anon_token,
            principal.user_id,
            request.client.host if request.client else None,
        )
    except loyalty_service.CustomerNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Unknown customer") from None
    except loyalty_service.RewardNotAvailable:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Reward not available") from None
    return CardState(**state)
