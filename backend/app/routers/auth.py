"""Authentication endpoints: register, login, and identity."""
from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.core.deps import Principal, get_current_principal
from app.core.ratelimit import rate_limit
from app.core.tokens import create_access_token
from app.schemas.auth import (
    LoginRequest,
    MeResponse,
    RegisterRequest,
    RegisterResponse,
    TokenResponse,
)
from app.services.auth_service import AuthError, authenticate
from app.services.onboarding import register_owner

router = APIRouter()


def _client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest, request: Request) -> RegisterResponse:
    user_id, tenant_id, role, slug = register_owner(
        body.cafe_name, body.email, body.password, _client_ip(request)
    )
    token = create_access_token(user_id, tenant_id, role)
    return RegisterResponse(access_token=token, cafe_slug=slug)


@router.post("/login", response_model=TokenResponse)
def login(
    body: LoginRequest,
    request: Request,
    _rl: None = Depends(rate_limit("login", 10)),
) -> TokenResponse:
    try:
        user_id, tenant_id, role = authenticate(
            body.cafe_slug, body.email, body.password, _client_ip(request)
        )
    except AuthError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid credentials") from None
    return TokenResponse(access_token=create_access_token(user_id, tenant_id, role))


@router.get("/me", response_model=MeResponse)
def me(principal: Principal = Depends(get_current_principal)) -> MeResponse:
    return MeResponse(
        user_id=principal.user_id, tenant_id=principal.tenant_id, role=principal.role
    )
