"""Public customer scan endpoints. No auth — the tenant is resolved from the
café slug embedded in the QR code.
"""
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.ratelimit import rate_limit
from app.schemas.loyalty import CardState, ScanRequest, ScanResponse
from app.services import loyalty as loyalty_service

router = APIRouter()


@router.post("/{cafe_slug}", response_model=ScanResponse)
def scan(
    cafe_slug: str,
    body: ScanRequest,
    _rl: None = Depends(rate_limit("scan", 30)),
) -> ScanResponse:
    try:
        state = loyalty_service.record_scan(cafe_slug, body.anon_token)
    except loyalty_service.TenantNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Unknown cafe") from None
    return ScanResponse(**state)


@router.get("/{cafe_slug}/card", response_model=CardState)
def card(cafe_slug: str, anon_token: str) -> CardState:
    try:
        state = loyalty_service.get_card_state(cafe_slug, anon_token)
    except loyalty_service.TenantNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Unknown cafe") from None
    except loyalty_service.CustomerNotFound:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No card for this token") from None
    return CardState(**state)
