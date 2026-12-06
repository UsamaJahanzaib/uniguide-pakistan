"""Authentication service: Argon2id, TOTP MFA, JWT access tokens,
DB-backed refresh rotation, revocation, and reuse detection.
"""

from datetime import datetime, timedelta, timezone
import uuid
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    generate_totp_secret,
    get_totp_provisioning_uri,
    hash_password,
    hash_refresh_token,
    verify_password,
    verify_totp_code,
)
from app.models.auth import User
from app.repositories.audit import AuditRepository
from app.repositories.auth import AuthRepository
from app.schemas.auth import TokenPairResponse


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = AuthRepository(db)
        self.audit = AuditRepository(db)
        self.settings = get_settings()

    def login(self, *, email: str, password: str, totp_code: str | None = None, ip_hash: str | None = None) -> TokenPairResponse:
        now = datetime.now(timezone.utc)
        user = self.repo.get_user_by_email(email)
        if not user or not user.is_active:
            self.audit.log_event(actor_id=None, actor_role="anonymous", action="LOGIN_FAIL", ip_hash=ip_hash, metadata={"email": email})
            self.db.commit()
            raise AppError("UNAUTHORIZED", "Invalid credentials", status_code=401)

        if user.locked_until and user.locked_until > now:
            raise AppError("ACCOUNT_LOCKED", "Account temporarily locked due to failed logins", status_code=423)

        if not verify_password(password, user.password_hash):
            user.failed_login_attempts += 1
            if user.failed_login_attempts >= self.settings.max_failed_logins:
                user.locked_until = now + timedelta(minutes=self.settings.lockout_minutes)
            self.audit.log_event(actor_id=user.user_id, actor_role=user.role, action="LOGIN_FAIL", ip_hash=ip_hash)
            self.db.commit()
            raise AppError("UNAUTHORIZED", "Invalid credentials", status_code=401)

        if user.mfa_enabled:
            if not totp_code or not user.totp_secret_encrypted or not verify_totp_code(user.totp_secret_encrypted, totp_code):
                self.audit.log_event(actor_id=user.user_id, actor_role=user.role, action="LOGIN_FAIL", ip_hash=ip_hash, metadata={"reason": "mfa_failed"})
                self.db.commit()
                raise AppError("MFA_REQUIRED", "Valid TOTP code required", status_code=401)

        user.failed_login_attempts = 0
        user.locked_until = None

        raw_refresh, refresh_hash = generate_refresh_token()
        expires_at = now + timedelta(days=self.settings.refresh_token_expire_days)
        self.repo.create_session(user_id=user.user_id, refresh_token_hash=refresh_hash, expires_at=expires_at)
        access = create_access_token(user.user_id, user.role)
        self.audit.log_event(actor_id=user.user_id, actor_role=user.role, action="LOGIN_SUCCESS", ip_hash=ip_hash)
        self.db.commit()

        return TokenPairResponse(access_token=access, refresh_token=raw_refresh, role=user.role)

    def refresh(self, *, raw_refresh_token: str, ip_hash: str | None = None) -> TokenPairResponse:
        now = datetime.now(timezone.utc)
        token_hash = hash_refresh_token(raw_refresh_token)
        sess = self.repo.get_session_by_hash(token_hash)
        if not sess:
            raise AppError("INVALID_REFRESH_TOKEN", "Refresh token not found", status_code=401)

        user = self.repo.get_user_by_id(sess.user_id)
        if not user or not user.is_active:
            raise AppError("UNAUTHORIZED", "User inactive", status_code=401)

        # Reuse detection: revoked refresh token presented again -> revoke all user sessions
        if sess.revoked_at is not None:
            self.repo.revoke_all_user_sessions(user.user_id, "refresh_token_reuse_detected")
            self.audit.log_event(
                actor_id=user.user_id,
                actor_role=user.role,
                action="TOKEN_REUSE_DETECTED",
                ip_hash=ip_hash,
                metadata={"reused_session_id": str(sess.session_id)},
            )
            self.db.commit()
            raise AppError("TOKEN_REUSE_DETECTED", "Refresh token reuse detected; all sessions revoked", status_code=401)

        if sess.expires_at <= now:
            sess.revoked_at = now
            sess.revoked_reason = "expired"
            self.db.commit()
            raise AppError("REFRESH_EXPIRED", "Refresh token expired", status_code=401)

        # Rotate refresh token
        raw_new, new_hash = generate_refresh_token()
        new_sess = self.repo.create_session(
            user_id=user.user_id,
            refresh_token_hash=new_hash,
            expires_at=now + timedelta(days=self.settings.refresh_token_expire_days),
        )
        sess.revoked_at = now
        sess.revoked_reason = "rotated"
        sess.replaced_by_session_id = new_sess.session_id

        access = create_access_token(user.user_id, user.role)
        self.db.commit()
        return TokenPairResponse(access_token=access, refresh_token=raw_new, role=user.role)

    def logout(self, *, raw_refresh_token: str, actor: User | None = None) -> None:
        now = datetime.now(timezone.utc)
        sess = self.repo.get_session_by_hash(hash_refresh_token(raw_refresh_token))
        if sess and sess.revoked_at is None:
            sess.revoked_at = now
            sess.revoked_reason = "logout"
            self.audit.log_event(
                actor_id=actor.user_id if actor else sess.user_id,
                actor_role=actor.role if actor else "unknown",
                action="LOGOUT",
            )
            self.db.commit()

    def enroll_mfa(self, *, actor: User) -> tuple[str, str]:
        secret = generate_totp_secret()
        actor.totp_secret_encrypted = secret
        actor.mfa_enabled = False
        self.audit.log_event(
            actor_id=actor.user_id,
            actor_role=actor.role,
            action="ROLE_CHANGE",
            entity_type="user",
            entity_id=actor.user_id,
            metadata={"mfa_action": "MFA_ENROLL_INITIATED"},
        )
        self.db.commit()
        return secret, get_totp_provisioning_uri(secret, actor.email)

    def verify_and_enable_mfa(self, *, actor: User, totp_code: str) -> None:
        if not actor.totp_secret_encrypted or not verify_totp_code(actor.totp_secret_encrypted, totp_code):
            raise AppError("INVALID_TOTP", "Invalid TOTP verification code", status_code=400)
        actor.mfa_enabled = True
        self.audit.log_event(
            actor_id=actor.user_id,
            actor_role=actor.role,
            action="ROLE_CHANGE",
            entity_type="user",
            entity_id=actor.user_id,
            metadata={"mfa_action": "MFA_ENABLED"},
        )
        self.db.commit()

    def change_password(self, *, actor: User, current_password: str, new_password: str) -> None:
        if not verify_password(current_password, actor.password_hash):
            raise AppError("INVALID_CREDENTIALS", "Current password is incorrect", status_code=401)
        actor.password_hash = hash_password(new_password)
        self.repo.revoke_all_user_sessions(actor.user_id, "password_changed")
        self.audit.log_event(
            actor_id=actor.user_id,
            actor_role=actor.role,
            action="SESSION_REVOKE",
            entity_type="user",
            entity_id=actor.user_id,
            metadata={"reason": "password_changed"},
        )
        self.db.commit()
