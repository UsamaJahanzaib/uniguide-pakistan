"""Health and readiness endpoints verifying PostgreSQL and distributed rate-limit Redis connectivity."""

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.rate_limit import RateLimitBackendError, RedisRateLimitStore
from app.db.session import get_db

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@router.get("/ready")
def readiness_check(db: Session = Depends(get_db)):
    checks: dict[str, str] = {}
    try:
        db.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception:
        checks["database"] = "unavailable"
        return JSONResponse(status_code=503, content={"status": "degraded", "checks": checks})

    settings = get_settings()
    rl_url = (settings.rate_limit_storage_url or "").strip()
    if settings.rate_limit_enabled and rl_url:
        try:
            RedisRateLimitStore(rl_url, timeout_seconds=settings.rate_limit_redis_timeout_seconds).ping()
            checks["redis"] = "ok"
        except RateLimitBackendError:
            checks["redis"] = "unavailable"
            return JSONResponse(status_code=503, content={"status": "degraded", "checks": checks})
    else:
        checks["redis"] = "not_configured"

    return {"status": "ready", "checks": checks}
