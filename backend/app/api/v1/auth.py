"""Authentication endpoints: login, refresh rotation, logout, and current-user profile."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.db.session import get_db
from app.models.auth import User
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    LogoutRequest,
    MfaEnrollResponse,
    MfaVerifyRequest,
    RefreshRequest,
    TokenPairResponse,
    UserSummary,
)
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenPairResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)) -> TokenPairResponse:
    return AuthService(db).login(email=body.email, password=body.password, totp_code=body.totp_code)


@router.post("/refresh", response_model=TokenPairResponse)
def refresh(body: RefreshRequest, db: Session = Depends(get_db)) -> TokenPairResponse:
    return AuthService(db).refresh(raw_refresh_token=body.refresh_token)


@router.post("/logout")
def logout(body: LogoutRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict[str, str]:
    AuthService(db).logout(raw_refresh_token=body.refresh_token, actor=user)
    return {"status": "logged_out"}


@router.get("/me", response_model=UserSummary)
def me(user: User = Depends(get_current_user)) -> UserSummary:
    return UserSummary(
        user_id=user.user_id,
        email=user.email,
        role=user.role,
        mfa_enabled=user.mfa_enabled,
        is_active=user.is_active,
    )


@router.post("/mfa/enroll", response_model=MfaEnrollResponse)
def enroll_mfa(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> MfaEnrollResponse:
    secret, uri = AuthService(db).enroll_mfa(actor=user)
    return MfaEnrollResponse(secret=secret, provisioning_uri=uri)


@router.post("/mfa/verify")
def verify_mfa(
    body: MfaVerifyRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict[str, bool]:
    AuthService(db).verify_and_enable_mfa(actor=user, totp_code=body.totp_code)
    return {"mfa_enabled": True}


@router.post("/change-password")
def change_password(
    body: ChangePasswordRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> dict[str, str]:
    AuthService(db).change_password(
        actor=user, current_password=body.current_password, new_password=body.new_password
    )
    return {"status": "password_updated"}
