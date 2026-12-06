"""Security, Argon2id, JWT expiry, refresh rotation/revocation/reuse, TOTP MFA, and two-person approval tests."""

import uuid
import pyotp
import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.security import create_access_token, generate_totp_secret, hash_password, verify_password
from app.models.auth import AuditEvent, User, UserSession
from app.models.institutions import Institution


def _create_user(db, *, email: str, password: str, role: str, mfa: bool = False) -> tuple[User, str | None]:
    secret = generate_totp_secret() if mfa else None
    u = User(
        user_id=uuid.uuid4(),
        email=email,
        password_hash=hash_password(password),
        role=role,
        is_active=True,
        mfa_enabled=mfa,
        totp_secret_encrypted=secret,
    )
    db.add(u)
    db.commit()
    return u, secret


def test_argon2id_password_hashing():
    hashed = hash_password("StrongPass!2026")
    assert hashed.startswith("$argon2id$")
    assert verify_password("StrongPass!2026", hashed) is True
    assert verify_password("WrongPass", hashed) is False


def test_expired_access_token_rejected(client, db_session):
    u, _ = _create_user(db_session, email=f"exp-{uuid.uuid4().hex[:6]}@uniguide.pk", password="Pass!1234", role="researcher")
    expired = create_access_token(u.user_id, u.role, expires_minutes=-5)
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {expired}"})
    assert r.status_code == 401


def test_refresh_rotation_revocation_and_reuse_detection(client, db_session):
    email = f"mfa-{uuid.uuid4().hex[:6]}@uniguide.pk"
    u, secret = _create_user(db_session, email=email, password="Reviewer!2026", role="reviewer", mfa=True)

    # Missing TOTP rejected
    r_no_totp = client.post("/api/v1/auth/login", json={"email": email, "password": "Reviewer!2026"})
    assert r_no_totp.status_code == 401

    # Valid TOTP succeeds
    code = pyotp.TOTP(secret).now()
    r_login = client.post("/api/v1/auth/login", json={"email": email, "password": "Reviewer!2026", "totp_code": code})
    assert r_login.status_code == 200
    rt1 = r_login.json()["refresh_token"]

    # Rotate rt1 -> rt2
    r_rot = client.post("/api/v1/auth/refresh", json={"refresh_token": rt1})
    assert r_rot.status_code == 200
    rt2 = r_rot.json()["refresh_token"]
    assert rt2 != rt1

    # Reuse old revoked rt1 -> revokes ALL sessions (including rt2) & logs TOKEN_REUSE_DETECTED
    r_reuse = client.post("/api/v1/auth/refresh", json={"refresh_token": rt1})
    assert r_reuse.status_code == 401
    assert r_reuse.json()["error"]["code"] == "TOKEN_REUSE_DETECTED"

    # rt2 is now also revoked (presenting it also triggers reuse detection)
    r_rt2 = client.post("/api/v1/auth/refresh", json={"refresh_token": rt2})
    assert r_rt2.status_code == 401
    assert r_rt2.json()["error"]["code"] == "TOKEN_REUSE_DETECTED"

    reuse_events = db_session.scalars(
        select(AuditEvent).where(AuditEvent.actor_id == u.user_id, AuditEvent.action == "TOKEN_REUSE_DETECTED")
    ).all()
    assert len(reuse_events) == 2

    # Fresh login + explicit logout revocation
    r_login2 = client.post("/api/v1/auth/login", json={"email": email, "password": "Reviewer!2026", "totp_code": pyotp.TOTP(secret).now()})
    assert r_login2.status_code == 200
    at2 = r_login2.json()["access_token"]
    rt3 = r_login2.json()["refresh_token"]
    r_out = client.post("/api/v1/auth/logout", json={"refresh_token": rt3}, headers={"Authorization": f"Bearer {at2}"})
    assert r_out.status_code == 200
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": rt3}).status_code == 401


def test_health_and_provenance_caveat_schemas(client):
    r_hp = client.get("/api/v1/health")
    assert r_hp.status_code == 200
    assert r_hp.json() == {"status": "ok", "database": "connected"}

    from app.schemas.common import CaveatItem, ProvenanceRef
    prov = ProvenanceRef(source_url=None, retrieved_at=None, provenance_status="source_unavailable")
    cav = CaveatItem(code="UNRESOLVED_CAMPUS", severity="warning", message="Campus unverified")
    assert prov.model_dump()["provenance_status"] == "source_unavailable"
    assert cav.model_dump()["code"] == "UNRESOLVED_CAMPUS"


def test_two_person_approval_and_unauthorized_publication(client, db_session):
    res_email = f"res-{uuid.uuid4().hex[:6]}@uniguide.pk"
    rev_email = f"rev-{uuid.uuid4().hex[:6]}@uniguide.pk"
    res_u, _ = _create_user(db_session, email=res_email, password="Res!2026", role="researcher")
    rev_u, rev_sec = _create_user(db_session, email=rev_email, password="Rev!2026", role="reviewer", mfa=True)

    inst = Institution(
        record_id=uuid.uuid4(),
        canonical_name="Workflow Uni",
        official_name_as_published="Workflow Uni",
        slug=f"wf-uni-{uuid.uuid4().hex[:6]}",
        sector="public",
        institution_type="university",
        province_territory="ICT",
        operational_status="active",
        verification_status="official_listed",
        publication_state="draft",
    )
    db_session.add(inst)
    db_session.commit()

    res_tok = client.post("/api/v1/auth/login", json={"email": res_email, "password": "Res!2026"}).json()["access_token"]
    rev_tok = client.post("/api/v1/auth/login", json={"email": rev_email, "password": "Rev!2026", "totp_code": pyotp.TOTP(rev_sec).now()}).json()["access_token"]

    # Unauthenticated cannot submit
    assert client.post(f"/api/v1/admin/workflow/institution/{inst.record_id}/submit", json={"reason": "Initial"}).status_code == 401

    # Researcher submits
    r_sub = client.post(
        f"/api/v1/admin/workflow/institution/{inst.record_id}/submit",
        json={"reason": "Ready for review"},
        headers={"Authorization": f"Bearer {res_tok}"},
    )
    assert r_sub.status_code == 200
    assert r_sub.json()["publication_state"] == "submitted"

    # Researcher cannot approve (403 FORBIDDEN)
    r_res_app = client.post(
        f"/api/v1/admin/workflow/institution/{inst.record_id}/approve",
        json={"reason": "Self approve attempt"},
        headers={"Authorization": f"Bearer {res_tok}"},
    )
    assert r_res_app.status_code == 403

    # Reviewer approves & publishes
    r_app = client.post(
        f"/api/v1/admin/workflow/institution/{inst.record_id}/approve",
        json={"reason": "Verified against HEC"},
        headers={"Authorization": f"Bearer {rev_tok}"},
    )
    assert r_app.status_code == 200
    assert r_app.json()["publication_state"] == "approved"

    r_pub = client.post(
        f"/api/v1/admin/workflow/institution/{inst.record_id}/publish",
        json={"reason": "Publish approved record"},
        headers={"Authorization": f"Bearer {rev_tok}"},
    )
    assert r_pub.status_code == 200
    assert r_pub.json()["publication_state"] == "published"

    # DB constraint check: self-approval directly in SQL fails
    bad_inst = Institution(
        record_id=uuid.uuid4(),
        canonical_name="DB Self Approve",
        official_name_as_published="DB Self Approve",
        slug=f"db-self-{uuid.uuid4().hex[:6]}",
        sector="public",
        institution_type="university",
        province_territory="ICT",
        operational_status="active",
        verification_status="official_listed",
        publication_state="approved",
        submitted_by=rev_u.user_id,
        approved_by=rev_u.user_id,
    )
    db_session.add(bad_inst)
    with pytest.raises(IntegrityError):
        db_session.flush()
    db_session.rollback()
