"""Stage 27 Staging Fail-Fast Validation & MFA-Required Single-Owner Tests (uniguide_pytest_isolated)."""

import uuid
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings, is_single_owner_actor
from app.core.security import generate_totp_secret, hash_password
from app.models.auth import User

ISOLATED_DSN = "postgresql+psycopg://postgres@127.0.0.1:55432/uniguide_pytest_isolated"


@pytest.mark.parametrize("bad_db", ["uniguide_dev", "uniguide_test_6b", "uniguide_preview_dev", "other_db"])
def test_s27_staging_rejects_non_staging_databases(bad_db: str):
    with pytest.raises(ValueError, match="uniguide_staging_s21"):
        Settings(
            app_env="staging",
            database_url=f"postgresql+psycopg://postgres@127.0.0.1:55432/{bad_db}",
            jwt_secret_key="s27-test-only-non-default-secret-min-32-chars",
            governance_policy="SINGLE_OWNER",
            single_owner_email="owner@example.com",
        )


def test_s27_staging_requires_single_owner_email_and_strong_jwt():
    with pytest.raises(ValueError, match="SINGLE_OWNER_EMAIL"):
        Settings(
            app_env="staging",
            database_url="postgresql+psycopg://postgres@127.0.0.1:55432/uniguide_staging_s21",
            jwt_secret_key="s27-test-only-non-default-secret-min-32-chars",
            governance_policy="SINGLE_OWNER",
            single_owner_email=None,
        )
    with pytest.raises(ValueError, match="JWT_SECRET_KEY"):
        Settings(
            app_env="staging",
            database_url="postgresql+psycopg://postgres@127.0.0.1:55432/uniguide_staging_s21",
            jwt_secret_key="changeme",
            governance_policy="SINGLE_OWNER",
            single_owner_email="owner@example.com",
        )


def test_s27_is_single_owner_actor_requires_mfa_and_exact_email():
    engine = create_engine(ISOLATED_DSN, pool_pre_ping=True, future=True)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    db = SessionLocal()
    owner_email = f"s27_unit_owner_{uuid.uuid4().hex[:8]}@uniguide.pk"
    cfg = Settings(
        app_env="staging",
        database_url="postgresql+psycopg://postgres@127.0.0.1:55432/uniguide_staging_s21",
        jwt_secret_key="s27-test-only-non-default-secret-min-32-chars",
        governance_policy="SINGLE_OWNER",
        single_owner_email=owner_email,
    )
    user = User(
        user_id=uuid.uuid4(),
        email=owner_email,
        password_hash=hash_password("StrongPass123!"),
        role="admin",
        is_active=True,
        mfa_enabled=False,
        totp_secret_encrypted=None,
    )
    db.add(user)
    db.commit()

    # Without MFA -> False
    assert is_single_owner_actor(cfg, user) is False

    # With MFA enabled but no secret -> False
    user.mfa_enabled = True
    assert is_single_owner_actor(cfg, user) is False

    # With MFA enabled and secret -> True
    user.totp_secret_encrypted = generate_totp_secret()
    assert is_single_owner_actor(cfg, user) is True

    # Under TWO_PERSON -> False
    two_person_cfg = Settings(
        app_env="development",
        database_url=ISOLATED_DSN,
        governance_policy="TWO_PERSON",
        single_owner_email=owner_email,
    )
    assert is_single_owner_actor(two_person_cfg, user) is False
    db.close()
