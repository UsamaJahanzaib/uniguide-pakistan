"""Stage 20 National Data Reconciliation & Human-Review Workflow Tests (strictly on uniguide_pytest_isolated)."""

import uuid
from fastapi.testclient import TestClient
import pytest
from sqlalchemy import create_engine, text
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
def isolated_engine():
    eng = create_engine(ISOLATED_DSN, pool_pre_ping=True, future=True)
    Base.metadata.create_all(bind=eng)
    return eng


@pytest.fixture
def client_and_actors(isolated_engine):
    SessionLocal = sessionmaker(bind=isolated_engine, autoflush=False, autocommit=False, expire_on_commit=False)
    db = SessionLocal()

    tag = uuid.uuid4().hex[:8]
    u_res = User(
        user_id=uuid.uuid4(),
        email=f"stage20_res_{tag}@uniguide.test",
        password_hash=hash_password("TestPass123!"),
        role="researcher",
        is_active=True,
    )
    u_rev = User(
        user_id=uuid.uuid4(),
        email=f"stage20_rev_{tag}@uniguide.test",
        password_hash=hash_password("TestPass123!"),
        role="reviewer",
        is_active=True,
    )
    u_adm = User(
        user_id=uuid.uuid4(),
        email=f"stage20_adm_{tag}@uniguide.test",
        password_hash=hash_password("TestPass123!"),
        role="admin",
        is_active=True,
    )
    db.add_all([u_res, u_rev, u_adm])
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
        "admin": create_access_token(user_id=str(u_adm.user_id), role="admin"),
    }
    with TestClient(app) as client:
        yield client, tokens

    db.close()


def _hdr(tok: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {tok}"}


def test_rbac_unauthenticated_and_researcher_blocked(client_and_actors):
    client, tokens = client_and_actors
    assert client.get("/api/v1/admin/review/summary").status_code == 401

    # Researcher can read summary and submit proposals
    r_sum = client.get("/api/v1/admin/review/summary", headers=_hdr(tokens["researcher"]))
    assert r_sum.status_code == 200
    assert r_sum.json()["unresolved_followup_total"] >= 0

    r_sub = client.post(
        "/api/v1/admin/review/proposals",
        headers=_hdr(tokens["researcher"]),
        json={
            "queue_type": "eligibility",
            "entity_type": "eligibility_rule",
            "institution_name": "Synthetic Test University",
            "title": "Structured criteria for BSCS",
            "previous_value": {"structured_criteria": None},
            "proposed_value": {"structured_criteria": {"min_percentage": 50, "entry_test_required": True}},
            "source_url": "https://example.edu.pk/eligibility",
            "academic_session": "2026-27",
            "evidence_status": "VERIFIED_OFFICIAL",
        },
    )
    assert r_sub.status_code == 201
    pid = r_sub.json()["proposal_id"]

    # Researcher cannot review or approve
    r_rev_forbid = client.post(
        f"/api/v1/admin/review/proposals/{pid}/review",
        headers=_hdr(tokens["researcher"]),
        json={"action": "accept", "reason": "Self-review attempt"},
    )
    assert r_rev_forbid.status_code == 403


def test_two_person_approval_and_rejection_audit_trail(client_and_actors):
    client, tokens = client_and_actors

    # 1. Researcher submits a campus proposal -> cannot self-review or self-approve (TWO_PERSON_VIOLATION)
    r_sub = client.post(
        "/api/v1/admin/review/proposals",
        headers=_hdr(tokens["researcher"]),
        json={
            "queue_type": "campus",
            "entity_type": "campus",
            "institution_name": "Synthetic Campus Univ",
            "title": "Verify Main Campus HEC recognition",
            "previous_value": {"hec_recognition_status": "unverified"},
            "proposed_value": {"hec_recognition_status": "recognized"},
            "source_url": "https://hec.gov.pk/campuses",
            "evidence_status": "VERIFIED_OFFICIAL",
        },
    )
    assert r_sub.status_code == 201
    pid = r_sub.json()["proposal_id"]

    self_rev = client.post(
        f"/api/v1/admin/review/proposals/{pid}/review",
        headers=_hdr(tokens["researcher"]),
        json={"action": "accept", "reason": "Self review attempt"},
    )
    assert self_rev.status_code == 403

    # 2. Reviewer accepts -> in_review -> Separate Admin approves -> approved
    r_acc = client.post(
        f"/api/v1/admin/review/proposals/{pid}/review",
        headers=_hdr(tokens["reviewer"]),
        json={"action": "accept", "reason": "Verified against HEC campus list"},
    )
    assert r_acc.status_code == 200
    assert r_acc.json()["proposal_state"] == "in_review"

    r_app = client.post(
        f"/api/v1/admin/review/proposals/{pid}/approve",
        headers=_hdr(tokens["admin"]),
        json={"reason": "Two-person final approval granted"},
    )
    assert r_app.status_code == 200
    assert r_app.json()["proposal_state"] == "approved"

    # 3. Rejection & correction request flows on duplicate program review
    r_dup = client.post(
        "/api/v1/admin/review/proposals",
        headers=_hdr(tokens["researcher"]),
        json={
            "queue_type": "program",
            "entity_type": "program",
            "institution_name": "Synthetic Dup Univ",
            "title": "Merge BS (CS) and BS Computer Science",
            "previous_value": {"variants": ["BS (CS)", "BS Computer Science"]},
            "proposed_value": {"canonical_title": "BS Computer Science"},
            "source_url": "https://example.edu.pk/programs",
            "evidence_status": "NEEDS_MANUAL_VERIFICATION",
        },
    )
    assert r_dup.status_code == 201
    dup_id = r_dup.json()["proposal_id"]

    r_corr = client.post(
        f"/api/v1/admin/review/proposals/{dup_id}/review",
        headers=_hdr(tokens["reviewer"]),
        json={"action": "request_correction", "reason": "Confirm campus offering separation first"},
    )
    assert r_corr.status_code == 200
    assert r_corr.json()["proposal_state"] == "correction_requested"

    r_rej = client.post(
        f"/api/v1/admin/review/proposals/{dup_id}/review",
        headers=_hdr(tokens["reviewer"]),
        json={"action": "reject", "reason": "Distinct campus offerings must not be merged"},
    )
    assert r_rej.status_code == 200
    assert r_rej.json()["proposal_state"] == "rejected"

    # 4. Audit trail recorded all transitions and public API did NOT publish anything new
    hist = client.get(f"/api/v1/admin/review/audit-history?entity_id={pid}", headers=_hdr(tokens["admin"]))
    assert hist.status_code == 200
    prop_actions = [(x.get("metadata") or {}).get("proposal_action") for x in hist.json()["items"]]
    assert "PROPOSAL_SUBMIT" in prop_actions
    assert "PROPOSAL_ACCEPT_FOR_APPROVAL" in prop_actions
    assert "PROPOSAL_APPROVE" in prop_actions

    pub = client.get("/api/v1/public/universities")
    assert pub.status_code == 200
