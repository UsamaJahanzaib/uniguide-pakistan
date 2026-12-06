"""FastAPI authentication and role-based authorization dependencies."""

import uuid
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.auth import User
from app.repositories.auth import AuthRepository

_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User:
    if not creds:
        raise AppError("UNAUTHORIZED", "Authentication required", status_code=401)
    try:
        payload = decode_access_token(creds.credentials)
        user_id = uuid.UUID(payload["sub"])
    except (jwt.PyJWTError, ValueError, KeyError):
        raise AppError("INVALID_TOKEN", "Invalid or expired access token", status_code=401)

    user = AuthRepository(db).get_user_by_id(user_id)
    if not user or not user.is_active:
        raise AppError("UNAUTHORIZED", "User account inactive or missing", status_code=401)
    return user


def require_roles(*allowed_roles: str):
    def _checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_roles:
            raise AppError("FORBIDDEN", f"Role '{user.role}' is not permitted", status_code=403)
        return user

    return _checker
