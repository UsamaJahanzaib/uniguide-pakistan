"""User and refresh-session repository."""

from datetime import datetime, timezone
import uuid
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.auth import User, UserSession


class AuthRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def get_user_by_id(self, user_id: uuid.UUID) -> User | None:
        return self.db.scalar(select(User).where(User.user_id == user_id))

    def create_session(
        self,
        *,
        user_id: uuid.UUID,
        refresh_token_hash: str,
        expires_at: datetime,
    ) -> UserSession:
        sess = UserSession(
            session_id=uuid.uuid4(),
            user_id=user_id,
            refresh_token_hash=refresh_token_hash,
            expires_at=expires_at,
        )
        self.db.add(sess)
        self.db.flush()
        return sess

    def get_session_by_hash(self, token_hash: str) -> UserSession | None:
        return self.db.scalar(select(UserSession).where(UserSession.refresh_token_hash == token_hash))

    def revoke_all_user_sessions(self, user_id: uuid.UUID, reason: str) -> None:
        now = datetime.now(timezone.utc)
        self.db.execute(
            update(UserSession)
            .where(UserSession.user_id == user_id, UserSession.revoked_at.is_(None))
            .values(revoked_at=now, revoked_reason=reason)
        )
