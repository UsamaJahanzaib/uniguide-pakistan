"""Stage 25 SINGLE_OWNER Governance Policy, Bulk Confirmation & Backward-Compatible TWO_PERSON Tests (uniguide_pytest_isolated)."""

import uuid
from fastapi.testclient import TestClient
import pyotp
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings
from app.core.security import generate_totp_secret, hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import create_app
from app.models.auth import User
from app.models.governance import ReviewProposal  # noqa: F401

ISOLATED_DSN = "postgresql+psycopg://postgres@127.0.0.1:55432/uniguide_pytest_isolated"


@pytest.fixture(scope="module")
def s25_engine():
    return create_engine(ISOLATED_DSN, pool_pre_ping=True, future=True)


def _setup_app(engine, policy: str):
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)
    db = SessionLocal()
    tag = uuid.uuid4().hex[:8]
    secret = generate_totp_secret()
    owner_email = f"s25_owner_{tag}@uniguide.pk"
    res_email = f"s25_res_{tag}@uniguide.pk"
    rev_email = f"s25_rev_{tag}@uniguide.pk"

    u_owner = User(
        user_id=uuid.uuid4(),
        email=owner_email,
        password_hash=hash_password("OwnerStrongPass123!"),
        role="admin",
        is_active=True,
        mfa_enabled=True,
        totp_secret_encrypted=secret,
    )
    u_res = User(user_id=uuid.uuid4(), email=res_email, password_hash=hash_password("ResPass123!"), role="researcher", is_active=True)
    u_rev = User(user_id=uuid.uuid4(), email=rev_email, password_hash=hash_password("RevPass123!"), role="reviewer", is_active=True)
    db.add_all([u_owner, u_res, u_rev])
    db.commit()

    app = create_app(
        Settings(
            app_env="development",
            database_url=ISOLATED_DSN,
            rate_limit_enabled=False,
            governance_policy=policy,
            single_owner_email=owner_email if policy == "SINGLE_OWNER" else None,
        )
    )

    def _override_db():
        s = SessionLocal()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _override_db
    return app, db, owner_email, secret, res_email, rev_email


def test_s25_single_owner_end_to_end_and_bulk_publish(s25_engine):
    app, db, owner_email, secret, res_email, rev_email = _setup_app(s25_engine, "SINGLE_OWNER")
    with TestClient(app) as client:
        # 1. MFA enforced for owner
        assert client.post("/api/v1/auth/login", json={"email": owner_email, "password": "OwnerStrongPass123!"}).status_code == 401
        login = client.post(
            "/api/v1/auth/login",
            json={"email": owner_email, "password": "OwnerStrongPass123!", "totp_code": pyotp.TOTP(secret).now()},
        )
        assert login.status_code == 200
        ohdr = {"Authorization": f"Bearer {login.json()['access_token']}"}

        # Governance status reflects SINGLE_OWNER
        gov = client.get("/api/v1/admin/review/governance-status", headers=ohdr).json()
        assert gov["governance_policy"] == "SINGLE_OWNER"
        assert gov["permissions"]["can_self_approve"] is True

        # 2. Owner submits -> reviews -> approves own proposal
        sub = client.post(
            "/api/v1/admin/review/proposals",
            headers=ohdr,
            json={
                "queue_type": "program",
                "entity_type": "program",
                "institution_name": "[TEST SYNTHETIC] Single-Owner Univ",
                "title": "Single-Owner Program Proposal",
                "previous_value": {"programs": 0},
                "proposed_value": {"programs": 5},
                "source_url": "https://hec.gov.pk/single-owner-test",
            },
        )
        assert sub.status_code == 201
        pid = sub.json()["proposal_id"]

        acc = client.post(
            f"/api/v1/admin/review/proposals/{pid}/review",
            headers=ohdr,
            json={"action": "accept", "reason": "Owner verified evidence"},
        )
        assert acc.status_code == 200
        assert acc.json()["proposal_state"] == "in_review"

        app_resp = client.post(
            f"/api/v1/admin/review/proposals/{pid}/approve",
            headers=ohdr,
            json={"reason": "Owner final approval under SINGLE_OWNER"},
        )
        assert app_resp.status_code == 200
        assert app_resp.json()["proposal_state"] == "approved"
        assert app_resp.json()["governance_policy"] == "SINGLE_OWNER"

        # 3. Audit history records SINGLE_OWNER metadata
        hist = client.get(f"/api/v1/admin/review/audit-history?entity_id={pid}", headers=ohdr).json()["items"]
        app_ev = [x for x in hist if (x.get("metadata") or {}).get("proposal_action") == "PROPOSAL_APPROVE"][0]
        assert app_ev["metadata"]["governance_policy"] == "SINGLE_OWNER"
        assert app_ev["metadata"]["previous_value"] == {"programs": 0}
        assert app_ev["metadata"]["approved_value"] == {"programs": 5}

        # 4. Ordinary researcher/reviewer STILL cannot approve own proposals
        res_tok = client.post("/api/v1/auth/login", json={"email": res_email, "password": "ResPass123!"}).json()["access_token"]
        rev_tok = client.post("/api/v1/auth/login", json={"email": rev_email, "password": "RevPass123!"}).json()["access_token"]

        rev_sub = client.post(
            "/api/v1/admin/review/proposals",
            headers={"Authorization": f"Bearer {rev_tok}"},
            json={
                "queue_type": "campus",
                "entity_type": "campus",
                "institution_name": "[TEST SYNTHETIC] Rev Test",
                "title": "Reviewer self-approval must stay blocked",
                "proposed_value": {"status": "recognized"},
                "source_url": "https://hec.gov.pk/rev-test",
            },
        )
        assert rev_sub.status_code == 201
        rpid = rev_sub.json()["proposal_id"]
        assert client.post(
            f"/api/v1/admin/review/proposals/{rpid}/review",
            headers={"Authorization": f"Bearer {rev_tok}"},
            json={"action": "accept", "reason": "Self review attempt"},
        ).status_code == 403
        assert client.post(
            f"/api/v1/admin/review/proposals/{rpid}/review",
            headers={"Authorization": f"Bearer {res_tok}"},
            json={"action": "accept", "reason": "Researcher review attempt"},
        ).status_code == 403

        # 5. Synthetic institution workflow + Bulk Publish strong confirmation
        tag_slug = f"s25-syn-{uuid.uuid4().hex[:6]}"
        inst_c = client.post(
            "/api/v1/admin/institutions",
            headers=ohdr,
            json={
                "canonical_name": f"[TEST SYNTHETIC] {tag_slug}",
                "official_name_as_published": f"[TEST SYNTHETIC] {tag_slug}",
                "slug": tag_slug,
                "sector": "public",
                "province_territory": "ICT",
                "detail_source_url": "https://hec.gov.pk/s25-syn",
                "submit_immediately": True,
                "reason": "Synthetic staging institution",
            },
        )
        assert inst_c.status_code == 201
        iid = inst_c.json()["entity_id"]
        assert client.post(f"/api/v1/admin/workflow/institution/{iid}/approve", headers=ohdr, json={"reason": "Owner approve"}).status_code == 200

        # Bulk publish rejects wrong confirmation / missing re-auth / non-admin
        assert client.post(
            "/api/v1/admin/workflow/bulk-publish",
            headers={"Authorization": f"Bearer {rev_tok}"},
            json={"items": [{"entity_type": "institution", "entity_id": iid}], "reason": "Non-admin attempt", "confirmation_phrase": "CONFIRM_BULK_PUBLISH", "current_password": "RevPass123!"},
        ).status_code == 403

        assert client.post(
            "/api/v1/admin/workflow/bulk-publish",
            headers=ohdr,
            json={"items": [{"entity_type": "institution", "entity_id": iid}], "reason": "Wrong pass", "confirmation_phrase": "CONFIRM_BULK_PUBLISH", "current_password": "WrongPassword!"},
        ).status_code == 401

        bp = client.post(
            "/api/v1/admin/workflow/bulk-publish",
            headers=ohdr,
            json={"items": [{"entity_type": "institution", "entity_id": iid}], "reason": "Owner bulk publish test", "confirmation_phrase": "CONFIRM_BULK_PUBLISH", "totp_code": pyotp.TOTP(secret).now()},
        )
        assert bp.status_code == 200
        assert bp.json()["published_count"] == 1
        assert bp.json()["governance_policy"] == "SINGLE_OWNER"

        # Archive synthetic test institution so public_institutions view stays clean for other tests
        assert client.post(f"/api/v1/admin/workflow/institution/{iid}/archive", headers=ohdr, json={"reason": "Cleanup test entity"}).status_code == 200
    db.close()


def test_s25_two_person_policy_still_blocks_owner_self_approval(s25_engine):
    app, db, owner_email, secret, _, _ = _setup_app(s25_engine, "TWO_PERSON")
    with TestClient(app) as client:
        login = client.post(
            "/api/v1/auth/login",
            json={"email": owner_email, "password": "OwnerStrongPass123!", "totp_code": pyotp.TOTP(secret).now()},
        )
        ohdr = {"Authorization": f"Bearer {login.json()['access_token']}"}
        sub = client.post(
            "/api/v1/admin/review/proposals",
            headers=ohdr,
            json={
                "queue_type": "program",
                "entity_type": "program",
                "institution_name": "[TEST SYNTHETIC] Two-Person Check",
                "title": "Blocked under TWO_PERSON",
                "proposed_value": {"programs": 1},
                "source_url": "https://hec.gov.pk/two-person-check",
            },
        )
        pid = sub.json()["proposal_id"]
        rev = client.post(
            f"/api/v1/admin/review/proposals/{pid}/review",
            headers=ohdr,
            json={"action": "accept", "reason": "Self review under TWO_PERSON"},
        )
        assert rev.status_code == 403
        assert rev.json()["error"]["code"] == "TWO_PERSON_VIOLATION"
    db.close()
