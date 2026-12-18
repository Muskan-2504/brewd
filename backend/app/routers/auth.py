"""Authentication endpoints: register, login, and identity."""
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.core.deps import Principal, get_current_principal, get_db
from app.core.passwords import hash_password, verify_password
from app.core.ratelimit import rate_limit
from app.core.tokens import create_access_token
from app.repositories import users as user_repo
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    MeResponse,
    RegisterRequest,
    RegisterResponse,
    TokenResponse,
)
from app.services.audit import write_audit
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


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    body: ChangePasswordRequest,
    request: Request,
    principal: Principal = Depends(get_current_principal),
    db: Session = Depends(get_db),
    _rl: None = Depends(rate_limit("change-password", 10)),
) -> Response:
    user = user_repo.get_user(db, principal.user_id)
    if user is None or not verify_password(body.current_password, user.password_hash):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is incorrect")
    user.password_hash = hash_password(body.new_password)
    write_audit(
        db,
        tenant_id=principal.tenant_id,
        actor_user_id=principal.user_id,
        action="user.password_changed",
        ip=_client_ip(request),
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
