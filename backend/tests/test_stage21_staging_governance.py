"""Stage 21 End-to-End Governance, Security, Concurrency & Resubmit Tests (uniguide_pytest_isolated)."""

from concurrent.futures import ThreadPoolExecutor
import uuid
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings
from app.core.security import create_access_token, hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import create_app
from app.models.auth import User
from app.models.governance import ReviewProposal  # noqa: F401

ISOLATED_DSN = "postgresql+psycopg://postgres@127.0.0.1:55432/uniguide_pytest_isolated"


@pytest.fixture(scope="module")
def s21_engine():
    eng = create_engine(ISOLATED_DSN, pool_pre_ping=True, future=True)
    Base.metadata.create_all(bind=eng)
    return eng


@pytest.fixture
def s21_ctx(s21_engine):
    SessionLocal = sessionmaker(bind=s21_engine, autoflush=False, autocommit=False, expire_on_commit=False)
    db = SessionLocal()
    tag = uuid.uuid4().hex[:8]
    u_res = User(user_id=uuid.uuid4(), email=f"s21_res_{tag}@uniguide.pk", password_hash=hash_password("TestPass123!"), role="researcher", is_active=True)
    u_rev = User(user_id=uuid.uuid4(), email=f"s21_rev_{tag}@uniguide.pk", password_hash=hash_password("TestPass123!"), role="reviewer", is_active=True)
    u_app = User(user_id=uuid.uuid4(), email=f"s21_app_{tag}@uniguide.pk", password_hash=hash_password("TestPass123!"), role="admin", is_active=True)
    u_inact = User(user_id=uuid.uuid4(), email=f"s21_inact_{tag}@uniguide.pk", password_hash=hash_password("TestPass123!"), role="researcher", is_active=False)
    db.add_all([u_res, u_rev, u_app, u_inact])
    db.commit()

    app = create_app(Settings(app_env="development", database_url=ISOLATED_DSN, rate_limit_enabled=False))

    def _override_db():
        s = SessionLocal()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _override_db
    tokens = {
        "researcher": create_access_token(user_id=str(u_res.user_id), role="researcher"),
        "reviewer": create_access_token(user_id=str(u_rev.user_id), role="reviewer"),
        "approver": create_access_token(user_id=str(u_app.user_id), role="admin"),
        "inactive": create_access_token(user_id=str(u_inact.user_id), role="researcher"),
    }
    with TestClient(app) as client:
        yield client, tokens, app
    db.close()


def _h(tok: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {tok}"}


def test_s21_full_e2e_correction_and_separate_approver_workflow(s21_ctx):
    client, tokens, _ = s21_ctx

    # Inactive / unauthenticated blocked
    assert client.get("/api/v1/admin/review/summary").status_code == 401
    assert client.get("/api/v1/admin/review/summary", headers=_h(tokens["inactive"])).status_code == 401

    # Missing/invalid evidence rejected
    bad_ev = client.post(
        "/api/v1/admin/review/proposals",
        headers=_h(tokens["researcher"]),
        json={
            "queue_type": "institution_identity",
            "entity_type": "institution",
            "institution_name": "[TEST SYNTHETIC] Staging Univ",
            "title": "Bad evidence URL",
            "proposed_value": {"canonical_name": "[TEST SYNTHETIC] Staging Univ"},
            "source_url": "not-a-url",
        },
    )
    assert bad_ev.status_code == 422

    # 1. Researcher submits synthetic institution proposal
    sub = client.post(
        "/api/v1/admin/review/proposals",
        headers=_h(tokens["researcher"]),
        json={
            "queue_type": "institution_identity",
            "entity_type": "institution",
            "institution_name": "[TEST SYNTHETIC] Staging Univ",
            "title": "Verify [TEST SYNTHETIC] Staging Univ identity",
            "previous_value": {"verification_status": "needs_review"},
            "proposed_value": {"verification_status": "official_listed", "test_marker": True},
            "source_url": "https://hec.gov.pk/synthetic-test-staging",
            "academic_session": "2026-27",
            "evidence_status": "VERIFIED_OFFICIAL",
        },
    )
    assert sub.status_code == 201
    pid = sub.json()["proposal_id"]

    # 2. Reviewer retrieves proposal & requests correction
    listed = client.get("/api/v1/admin/review/proposals?queue_type=institution_identity", headers=_h(tokens["reviewer"]))
    assert listed.status_code == 200
    assert any(p["proposal_id"] == pid for p in listed.json())

    # Cannot approve before reviewer accepts
    early_app = client.post(
        f"/api/v1/admin/review/proposals/{pid}/approve",
        headers=_h(tokens["approver"]),
        json={"reason": "Premature approve"},
    )
    assert early_app.status_code == 409

    corr = client.post(
        f"/api/v1/admin/review/proposals/{pid}/review",
        headers=_h(tokens["reviewer"]),
        json={"action": "request_correction", "reason": "Add charter reference"},
    )
    assert corr.status_code == 200
    assert corr.json()["proposal_state"] == "correction_requested"

    # 3. Researcher submits correction (resubmit)
    resub = client.post(
        f"/api/v1/admin/review/proposals/{pid}/resubmit",
        headers=_h(tokens["researcher"]),
        json={
            "proposed_value": {"verification_status": "official_listed", "charter": "SYNTHETIC-ACT-2026"},
            "source_url": "https://hec.gov.pk/synthetic-test-staging-v2",
            "reason": "Added synthetic charter reference",
        },
    )
    assert resub.status_code == 200
    assert resub.json()["proposal_state"] == "submitted"

    # 4. Reviewer accepts corrected proposal -> in_review
    acc = client.post(
        f"/api/v1/admin/review/proposals/{pid}/review",
        headers=_h(tokens["reviewer"]),
        json={"action": "accept", "reason": "Charter verified"},
    )
    assert acc.status_code == 200
    assert acc.json()["proposal_state"] == "in_review"

    # 5. Reviewer CANNOT bypass separate approver requirement
    rev_self_app = client.post(
        f"/api/v1/admin/review/proposals/{pid}/approve",
        headers=_h(tokens["reviewer"]),
        json={"reason": "Reviewer bypass attempt"},
    )
    assert rev_self_app.status_code == 403
    assert rev_self_app.json()["error"]["code"] == "SEPARATE_APPROVER_REQUIRED"

    # Researcher CANNOT approve own submission
    res_self_app = client.post(
        f"/api/v1/admin/review/proposals/{pid}/approve",
        headers=_h(tokens["researcher"]),
        json={"reason": "Researcher bypass attempt"},
    )
    assert res_self_app.status_code == 403

    # 6. Different authorized Approver performs final approval
    app_resp = client.post(
        f"/api/v1/admin/review/proposals/{pid}/approve",
        headers=_h(tokens["approver"]),
        json={"reason": "Final staging approval granted"},
    )
    assert app_resp.status_code == 200
    assert app_resp.json()["proposal_state"] == "approved"

    # Repeated approval rejected (409)
    rep = client.post(
        f"/api/v1/admin/review/proposals/{pid}/approve",
        headers=_h(tokens["approver"]),
        json={"reason": "Duplicate approve"},
    )
    assert rep.status_code == 409

    # 7. Audit history integrity & public API non-leakage
    hist = client.get(f"/api/v1/admin/review/audit-history?entity_id={pid}", headers=_h(tokens["approver"]))
    assert hist.status_code == 200
    p_actions = [(x.get("metadata") or {}).get("proposal_action") for x in hist.json()["items"]]
    for expected in ("PROPOSAL_SUBMIT", "PROPOSAL_REQUEST_CORRECTION", "PROPOSAL_RESUBMIT", "PROPOSAL_ACCEPT_FOR_APPROVAL", "PROPOSAL_APPROVE"):
        assert expected in p_actions

    pub = client.get("/api/v1/public/universities?q=SYNTHETIC")
    assert pub.status_code == 200
    assert pub.json()["total"] == 0


def test_s21_concurrent_review_serialization(s21_ctx):
    client, tokens, app = s21_ctx
    sub = client.post(
        "/api/v1/admin/review/proposals",
        headers=_h(tokens["researcher"]),
        json={
            "queue_type": "program",
            "entity_type": "program",
            "institution_name": "[TEST SYNTHETIC] Concurrency Univ",
            "title": "Concurrent Review Target",
            "proposed_value": {"official_title": "BS Synthetic Engineering"},
            "source_url": "https://example.edu.pk/concurrent-test",
        },
    )
    assert sub.status_code == 201
    pid = sub.json()["proposal_id"]

    def _do_review():
        with TestClient(app) as c:
            return c.post(
                f"/api/v1/admin/review/proposals/{pid}/review",
                headers=_h(tokens["reviewer"]),
                json={"action": "accept", "reason": "Concurrent accept"},
            ).status_code

    with ThreadPoolExecutor(max_workers=2) as ex:
        codes = sorted([f.result() for f in (ex.submit(_do_review), ex.submit(_do_review))])
    assert codes == [200, 409]
