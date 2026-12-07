"""Environment-driven application configuration via Pydantic Settings with production safety guards."""

from functools import lru_cache
import os
from pathlib import Path
from typing import Any, Literal
from urllib.parse import urlparse, urlunparse
from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
STAGING_REQUIRED_DB_NAME = "uniguide_staging_s21"
FORBIDDEN_STAGING_DBS = frozenset({"uniguide_dev", "uniguide_test_6b", "uniguide_preview_dev"})


def extract_database_name(url: str | None) -> str:
    """Return the PostgreSQL database name from a SQLAlchemy/libpq URL."""
    if not url or not url.strip():
        return ""
    return urlparse(url.strip()).path.lstrip("/").split("/")[0]


def _resolve_env_file() -> str:
    """Select ENV_FILE, or .env.staging when APP_ENV=staging, else .env."""
    explicit = os.environ.get("ENV_FILE", "").strip()
    if explicit:
        return explicit
    if os.environ.get("APP_ENV", "").strip().lower() == "staging":
        staging_env = BACKEND_DIR / ".env.staging"
        if staging_env.is_file():
            return str(staging_env)
    default_env = BACKEND_DIR / ".env"
    return str(default_env) if default_env.is_file() else ".env"

INSECURE_JWT_SECRETS = frozenset({
    "",
    "dev-only-override-via-env-min-32-chars",
    "replace_with_min_32_char_random_secret",
    "changeme",
    "secret",
    "development",
    "stage8a-e2e-local-only-secret-key-min-32-chars",
    "stage9a-disposable-secret-key-min-32-chars",
})


def sanitize_redis_url(url: str | None) -> str:
    """Return Redis URL with userinfo/credentials redacted for safe logging."""
    if not url:
        return "<unset>"
    try:
        parsed = urlparse(url)
        host_port = parsed.hostname or "<missing-host>"
        if parsed.port:
            host_port = f"{host_port}:{parsed.port}"
        netloc = f"***@{host_port}" if (parsed.username or parsed.password) else host_port
        return urlunparse((parsed.scheme, netloc, parsed.path, "", "", ""))
    except Exception:
        return "<malformed-redis-url>"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    app_name: str = "UniGuide Pakistan API"
    log_level: str = "INFO"
    enable_api_docs: bool | None = None
    max_request_bytes: int = 1_048_576

    database_url: str = "postgresql+psycopg://postgres@127.0.0.1:55432/uniguide_dev"
    public_ro_database_url: str | None = None
    enable_preview_mode: bool = False
    preview_database_url: str | None = None

    jwt_secret_key: str = "dev-only-override-via-env-min-32-chars"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    max_failed_logins: int = 5
    lockout_minutes: int = 15

    # CORS configuration (override via CORS_ALLOWED_ORIGINS in production)
    cors_allowed_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"]
    )
    cors_allow_methods: list[str] = Field(
        default_factory=lambda: ["GET", "POST", "PUT", "PATCH", "OPTIONS"]
    )
    cors_allow_headers: list[str] = Field(
        default_factory=lambda: ["Authorization", "Content-Type", "X-Request-ID"]
    )

    # Trusted reverse proxies (IPs or CIDRs, e.g., ["127.0.0.1", "10.0.0.0/8"])
    trusted_proxies: list[str] = Field(default_factory=list)

    # API rate limiting (format: "<max_requests>/<window_seconds>")
    rate_limit_enabled: bool = True
    rate_limit_storage_url: str | None = None
    rate_limit_redis_timeout_seconds: float = 1.5
    rate_limit_key_prefix: str = "uniguide:rl"
    rate_limit_auth_login: str = "10/60"
    rate_limit_auth_mfa: str = "10/60"
    rate_limit_auth_refresh: str = "20/60"
    rate_limit_public_read: str = "120/60"
    rate_limit_public_compare: str = "30/60"
    rate_limit_admin_write: str = "60/60"

    # Governance approval policy: TWO_PERSON (default) or explicit SINGLE_OWNER (admin owner only)
    governance_policy: Literal["TWO_PERSON", "SINGLE_OWNER"] = "TWO_PERSON"
    single_owner_email: str | None = None

    @model_validator(mode="after")
    def validate_production_security(self) -> "Settings":
        for attr in ("database_url", "public_ro_database_url", "preview_database_url"):
            val = getattr(self, attr)
            if val and val.strip():
                v = val.strip()
                if v.startswith("postgres://"):
                    setattr(self, attr, "postgresql+psycopg://" + v[len("postgres://"):])
                elif v.startswith("postgresql://"):
                    setattr(self, attr, "postgresql+psycopg://" + v[len("postgresql://"):])

        env = self.app_env.strip().lower()
        if "*" in self.cors_allowed_origins:
            raise ValueError("Wildcard '*' is forbidden in cors_allowed_origins when credentials are enabled.")

        if self.rate_limit_storage_url is not None and self.rate_limit_storage_url.strip():
            parsed = urlparse(self.rate_limit_storage_url.strip())
            if parsed.scheme not in ("redis", "rediss") or not parsed.hostname:
                raise ValueError(
                    f"Unsupported or malformed RATE_LIMIT_STORAGE_URL ({sanitize_redis_url(self.rate_limit_storage_url)}); "
                    "expected redis:// or rediss:// URL with a valid hostname."
                )

        if env == "staging":
            db_name = extract_database_name(self.database_url)
            if db_name in FORBIDDEN_STAGING_DBS or db_name != STAGING_REQUIRED_DB_NAME:
                raise ValueError(
                    f"Staging startup rejected: DATABASE_URL must target '{STAGING_REQUIRED_DB_NAME}' exclusively (got '{db_name or '<unset>'}')."
                )
            for label, opt_url in (("PUBLIC_RO_DATABASE_URL", self.public_ro_database_url), ("PREVIEW_DATABASE_URL", self.preview_database_url)):
                if opt_url and opt_url.strip():
                    opt_db = extract_database_name(opt_url)
                    if opt_db in FORBIDDEN_STAGING_DBS or opt_db != STAGING_REQUIRED_DB_NAME:
                        raise ValueError(
                            f"Staging startup rejected: {label} cannot target '{opt_db or '<unset>'}' in staging."
                        )
            if self.enable_preview_mode:
                raise ValueError("Staging startup rejected: ENABLE_PREVIEW_MODE must be false in staging.")
            secret = self.jwt_secret_key.strip()
            if not secret or secret.lower() in INSECURE_JWT_SECRETS or len(secret) < 32:
                raise ValueError(
                    "Staging startup rejected: JWT_SECRET_KEY must be a non-default secret of at least 32 characters."
                )
            if self.governance_policy == "SINGLE_OWNER":
                owner_email = (self.single_owner_email or "").strip()
                if not owner_email or "@" not in owner_email:
                    raise ValueError(
                        "Staging startup rejected: SINGLE_OWNER_EMAIL must be configured when GOVERNANCE_POLICY=SINGLE_OWNER."
                    )

        if env == "preview":
            db_name = extract_database_name(self.database_url)
            forbidden_preview = FORBIDDEN_STAGING_DBS | {STAGING_REQUIRED_DB_NAME}
            if not db_name or db_name in forbidden_preview:
                raise ValueError(
                    f"Preview startup rejected: DATABASE_URL cannot target '{db_name or '<unset>'}' in preview."
                )
            if self.enable_preview_mode:
                raise ValueError("Preview startup rejected: ENABLE_PREVIEW_MODE must be false in preview.")
            secret = self.jwt_secret_key.strip()
            if not secret or secret.lower() in INSECURE_JWT_SECRETS or len(secret) < 32:
                raise ValueError(
                    "Preview startup rejected: JWT_SECRET_KEY must be a non-default secret of at least 32 characters."
                )
            if self.governance_policy == "SINGLE_OWNER":
                owner_email = (self.single_owner_email or "").strip()
                if not owner_email or "@" not in owner_email:
                    raise ValueError(
                        "Preview startup rejected: SINGLE_OWNER_EMAIL must be configured when GOVERNANCE_POLICY=SINGLE_OWNER."
                    )

        if env == "production":
            if self.enable_preview_mode or (self.preview_database_url and self.preview_database_url.strip()):
                raise ValueError(
                    "Production startup rejected: ENABLE_PREVIEW_MODE and PREVIEW_DATABASE_URL are forbidden in production."
                )
            secret = self.jwt_secret_key.strip()
            if not secret or secret.lower() in INSECURE_JWT_SECRETS or len(secret) < 32:
                raise ValueError(
                    "Production startup rejected: JWT_SECRET_KEY must be a non-default secret of at least 32 characters."
                )
            if self.rate_limit_enabled:
                rl_url = (self.rate_limit_storage_url or "").strip()
                if not rl_url:
                    raise ValueError(
                        "Production startup rejected: RATE_LIMIT_STORAGE_URL (redis:// or rediss://) is mandatory in production."
                    )
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(_env_file=_resolve_env_file())


def is_single_owner_actor(settings: Settings, actor: Any) -> bool:
    """Return True iff SINGLE_OWNER policy is active and actor is the MFA-verified active admin owner."""
    if settings.governance_policy != "SINGLE_OWNER":
        return False
    if getattr(actor, "role", None) != "admin" or getattr(actor, "is_active", False) is not True:
        return False
    if getattr(actor, "mfa_enabled", False) is not True or not getattr(actor, "totp_secret_encrypted", None):
        return False
    owner_email = (settings.single_owner_email or "").strip().lower()
    if not owner_email:
        return False
    return getattr(actor, "email", "").strip().lower() == owner_email
