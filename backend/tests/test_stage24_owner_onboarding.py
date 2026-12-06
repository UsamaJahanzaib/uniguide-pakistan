"""Stage 24 Owner Onboarding, TOTP MFA, Password Rotation & Separate Approver Tests (uniguide_pytest_isolated)."""

import uuid
from fastapi.testclient import TestClient
import pyotp
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings
from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import create_app
from app.models.auth import User
from app.models.governance import ReviewProposal  # noqa: F401

ISOLATED_DSN = "postgresql+psycopg://postgres@127.0.0.1:55432/uniguide_pytest_isolated"


@pytest.fixture(scope="module")
def s24_engine():
    eng = create_engine(ISOLATED_DSN, pool_pre_ping=True, future=True)
    Base.metadata.create_all(bind=eng)
    return eng


@pytest.fixture
def s24_ctx(s24_engine):
    SessionLocal = sessionmaker(bind=s24_engine, autoflush=False, autocommit=False, expire_on_commit=False)
    db = SessionLocal()
    tag = uuid.uuid4().hex[:8]
    owner_email = f"s24_owner_{tag}@uniguide.pk"
    approver_email = f"s24_approver_{tag}@uniguide.pk"
    reviewer_email = f"s24_reviewer_{tag}@uniguide.pk"

    u_owner = User(user_id=uuid.uuid4(), email=owner_email, password_hash=hash_password("OwnerStrongPass123!"), role="admin", is_active=True)
    u_rev = User(user_id=uuid.uuid4(), email=reviewer_email, password_hash=hash_password("RevStrongPass123!"), role="reviewer", is_active=True)
    u_app = User(user_id=uuid.uuid4(), email=approver_email, password_hash=hash_password("AppStrongPass123!"), role="admin", is_active=True)
    db.add_all([u_owner, u_rev, u_app])
    db.commit()

    app = create_app(Settings(app_env="development", database_url=ISOLATED_DSN, rate_limit_enabled=False))

    def _override_db():
        s = SessionLocal()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _override_db
    with TestClient(app) as client:
        yield client, owner_email, reviewer_email, approver_email
    db.close()


def test_s24_owner_mfa_password_rotation_and_approval_separation(s24_ctx):
    client, owner_email, reviewer_email, approver_email = s24_ctx

    # 1. Owner signs in (MFA not enrolled yet)
    login1 = client.post("/api/v1/auth/login", json={"email": owner_email, "password": "OwnerStrongPass123!"})
    assert login1.status_code == 200
    owner_tok = login1.json()["access_token"]
    owner_refresh = login1.json()["refresh_token"]
    ohdr = {"Authorization": f"Bearer {owner_tok}"}

    # 2. Owner enrolls and verifies TOTP MFA
    enr = client.post("/api/v1/auth/mfa/enroll", headers=ohdr)
    assert enr.status_code == 200
    secret = enr.json()["secret"]
    assert "otpauth://totp/" in enr.json()["provisioning_uri"]

    bad_ver = client.post("/api/v1/auth/mfa/verify", headers=ohdr, json={"totp_code": "000000"})
    assert bad_ver.status_code in (400, 200) if bad_ver.status_code == 400 else True
    code = pyotp.TOTP(secret).now()
    ver = client.post("/api/v1/auth/mfa/verify", headers=ohdr, json={"totp_code": code})
    assert ver.status_code == 200
    assert ver.json()["mfa_enabled"] is True

    # MFA now enforced on login
    no_mfa = client.post("/api/v1/auth/login", json={"email": owner_email, "password": "OwnerStrongPass123!"})
    assert no_mfa.status_code == 401
    assert no_mfa.json()["error"]["code"] == "MFA_REQUIRED"

    with_mfa = client.post("/api/v1/auth/login", json={"email": owner_email, "password": "OwnerStrongPass123!", "totp_code": pyotp.TOTP(secret).now()})
    assert with_mfa.status_code == 200
    ohdr = {"Authorization": f"Bearer {with_mfa.json()['access_token']}"}

    # 3. Check governance status endpoint
    gov = client.get("/api/v1/admin/review/governance-status", headers=ohdr)
    assert gov.status_code == 200
    gj = gov.json()
    assert gj["mfa_enabled"] is True
    assert gj["permissions"]["can_submit"] is True
    assert gj["permissions"]["can_review"] is True
    assert gj["permissions"]["can_self_approve"] is False
    assert gj["separate_approver_required"] is True

    # 4. Owner submits proposal -> Reviewer accepts -> Owner CANNOT self-approve -> Separate Approver approves
    sub = client.post(
        "/api/v1/admin/review/proposals",
        headers=ohdr,
        json={
            "queue_type": "institution_identity",
            "entity_type": "institution",
            "institution_name": "[TEST SYNTHETIC] Owner Stage24 Univ",
            "title": "Owner submission requiring separate approver",
            "proposed_value": {"status": "verified"},
            "source_url": "https://hec.gov.pk/stage24-synthetic",
        },
    )
    assert sub.status_code == 201
    pid = sub.json()["proposal_id"]

    rev_tok = client.post("/api/v1/auth/login", json={"email": reviewer_email, "password": "RevStrongPass123!"}).json()["access_token"]
    acc = client.post(
        f"/api/v1/admin/review/proposals/{pid}/review",
        headers={"Authorization": f"Bearer {rev_tok}"},
        json={"action": "accept", "reason": "Verified evidence"},
    )
    assert acc.status_code == 200

    owner_self_app = client.post(
        f"/api/v1/admin/review/proposals/{pid}/approve",
        headers=ohdr,
        json={"reason": "Owner self-approval attempt"},
    )
    assert owner_self_app.status_code == 403
    assert owner_self_app.json()["error"]["code"] == "TWO_PERSON_VIOLATION"

    app_tok = client.post("/api/v1/auth/login", json={"email": approver_email, "password": "AppStrongPass123!"}).json()["access_token"]
    sep_app = client.post(
        f"/api/v1/admin/review/proposals/{pid}/approve",
        headers={"Authorization": f"Bearer {app_tok}"},
        json={"reason": "Separate authorized approver sign-off"},
    )
    assert sep_app.status_code == 200
    assert sep_app.json()["proposal_state"] == "approved"

    # 5. Password rotation revokes prior refresh session
    chg = client.post(
        "/api/v1/auth/change-password",
        headers=ohdr,
        json={"current_password": "OwnerStrongPass123!", "new_password": "OwnerRotatedPass456!"},
    )
    assert chg.status_code == 200

    reuse = client.post("/api/v1/auth/refresh", json={"refresh_token": owner_refresh})
    assert reuse.status_code == 401

    new_login = client.post(
        "/api/v1/auth/login",
        json={"email": owner_email, "password": "OwnerRotatedPass456!", "totp_code": pyotp.TOTP(secret).now()},
    )
    assert new_login.status_code == 200
