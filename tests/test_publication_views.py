"""Publication views and uniguide_public_ro DB permission enforcement tests."""

from datetime import date, timedelta
import uuid

import pytest
from sqlalchemy import text
from sqlalchemy.exc import ProgrammingError

from app.core.security import hash_password
from app.models.academics import AdmissionCycle, FeeSchedule, Program, ProgramOffering
from app.models.auth import User
from app.models.institutions import Campus, Institution
from app.models.regulatory import AccreditationBody, ProgramAccreditation


def test_publication_views_and_public_ro_permissions(db_session):
    sub = User(user_id=uuid.uuid4(), email=f"p-sub-{uuid.uuid4().hex[:6]}@u.pk", password_hash=hash_password("x"), role="researcher")
    rev = User(user_id=uuid.uuid4(), email=f"p-rev-{uuid.uuid4().hex[:6]}@u.pk", password_hash=hash_password("x"), role="reviewer")
    db_session.add_all([sub, rev])
    db_session.flush()

    now_dt = date.today()

    # 1. Published active official institution (classification_pending) + suspended institution
    i_pub = Institution(
        record_id=uuid.uuid4(), canonical_name="Pub Pending Uni", official_name_as_published="Pub Pending Uni",
        slug=f"pub-pend-{uuid.uuid4().hex[:6]}", sector="public", institution_type="classification_pending",
        province_territory="ICT", operational_status="active", verification_status="official_listed",
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
    )
    i_susp = Institution(
        record_id=uuid.uuid4(), canonical_name="Suspended Uni", official_name_as_published="Suspended Uni",
        slug=f"susp-{uuid.uuid4().hex[:6]}", sector="private", institution_type="university",
        province_territory="Sindh", operational_status="suspended", verification_status="needs_review",
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
    )
    db_session.add_all([i_pub, i_susp])
    db_session.flush()

    # 2. Unresolved campus offering (campus_id=None)
    prog = Program(
        program_id=uuid.uuid4(), institution_id=i_pub.record_id, official_title="BS AI",
        normalized_title="bs ai", level="undergraduate", mode="on_campus", verification_status="official_listed",
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
    )
    db_session.add(prog)
    db_session.flush()
    off = ProgramOffering(
        offering_id=uuid.uuid4(), program_id=prog.program_id, campus_id=None, institution_id=i_pub.record_id,
        raw_campus_name="Pothohar Site", campus_resolution_status="unresolved_campus", mode="on_campus",
        verification_status="official_listed", publication_state="published",
        submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
    )
    db_session.add(off)

    # 3. Admissions: current vs stale_open_claim
    a_cur = AdmissionCycle(
        cycle_id=uuid.uuid4(), institution_id=i_pub.record_id, cycle_name="Fall Current",
        application_deadline_date=now_dt + timedelta(days=15), admission_status="open",
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
    )
    a_stale = AdmissionCycle(
        cycle_id=uuid.uuid4(), institution_id=i_pub.record_id, cycle_name="Fall Stale",
        application_deadline_date=now_dt - timedelta(days=15), admission_status="open",
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
    )
    db_session.add_all([a_cur, a_stale])

    # 4. Fees: current vs historical
    f_cur = FeeSchedule(
        schedule_id=uuid.uuid4(), institution_id=i_pub.record_id, academic_session="2026-2027",
        session_start_year=2026, session_end_year=2027, is_session_dated=True, currency="PKR",
        billing_basis="per_semester", verification_status="official_listed",
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
    )
    f_hist = FeeSchedule(
        schedule_id=uuid.uuid4(), institution_id=i_pub.record_id, academic_session="2023-2024",
        session_start_year=2023, session_end_year=2024, is_session_dated=True, currency="PKR",
        billing_basis="per_semester", verification_status="official_listed",
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
    )
    db_session.add_all([f_cur, f_hist])

    # 5. Accreditations: 2024-2027, 2024-2025, undated, conditional, expired
    body = AccreditationBody(record_id=uuid.uuid4(), authority_code=f"PEC-{uuid.uuid4().hex[:4]}", name="PEC", acronym="PEC")
    db_session.add(body)
    db_session.flush()
    accs = [
        ProgramAccreditation(
            record_id=uuid.uuid4(), accreditation_body_id=body.record_id, authority_acronym="PEC",
            program_title="BS 2024-2027", status_normalized="accredited",
            valid_from_date=date(2024, 1, 1), valid_to_date=date(2027, 12, 31), validity_precision="year_end",
            verification_status="official_listed", publication_state="published",
            submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
        ),
        ProgramAccreditation(
            record_id=uuid.uuid4(), accreditation_body_id=body.record_id, authority_acronym="PEC",
            program_title="BS 2024-2025", status_normalized="accredited",
            valid_from_date=date(2024, 1, 1), valid_to_date=date(2025, 12, 31), validity_precision="year_end",
            verification_status="official_listed", publication_state="published",
            submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
        ),
        ProgramAccreditation(
            record_id=uuid.uuid4(), accreditation_body_id=body.record_id, authority_acronym="PEC",
            program_title="BS Undated", status_normalized="accredited",
            valid_to_date=None, validity_precision="undated",
            verification_status="official_listed", publication_state="published",
            submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
        ),
        ProgramAccreditation(
            record_id=uuid.uuid4(), accreditation_body_id=body.record_id, authority_acronym="PEC",
            program_title="BS Conditional", status_normalized="conditional_or_provisional",
            verification_status="official_listed", publication_state="published",
            submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
        ),
        ProgramAccreditation(
            record_id=uuid.uuid4(), accreditation_body_id=body.record_id, authority_acronym="PEC",
            program_title="BS Expired", status_normalized="expired",
            verification_status="expired", publication_state="published",
            submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_dt,
        ),
    ]
    db_session.add_all(accs)
    db_session.commit()

    i_pub_id = i_pub.record_id
    i_susp_id = i_susp.record_id
    off_id = off.offering_id
    a_cur_id = a_cur.cycle_id
    a_stale_id = a_stale.cycle_id
    f_cur_id = f_cur.schedule_id
    f_hist_id = f_hist.schedule_id
    body_id = body.record_id

    # Test as uniguide_public_ro
    db_session.execute(text("SET LOCAL ROLE uniguide_public_ro;"))

    # Underlying private tables must be inaccessible
    with pytest.raises(ProgrammingError):
        db_session.execute(text("SELECT COUNT(*) FROM users;"))
    db_session.rollback()

    db_session.execute(text("SET LOCAL ROLE uniguide_public_ro;"))
    with pytest.raises(ProgrammingError):
        db_session.execute(text("SELECT COUNT(*) FROM institutions;"))
    db_session.rollback()

    # Public role cannot modify publication views or read private/audit tables
    db_session.execute(text("SET LOCAL ROLE uniguide_public_ro;"))
    with pytest.raises(ProgrammingError):
        db_session.execute(text("INSERT INTO published_institutions (institution_id, canonical_name, official_name_as_published, slug, sector, institution_type, province_territory, operational_status, verification_status) VALUES (gen_random_uuid(), 'X', 'X', 'x', 'public', 'university', 'ICT', 'active', 'official_listed');"))
    db_session.rollback()

    db_session.execute(text("SET LOCAL ROLE uniguide_public_ro;"))
    with pytest.raises(ProgrammingError):
        db_session.execute(text("UPDATE published_institutions SET canonical_name = 'Hacked';"))
    db_session.rollback()

    db_session.execute(text("SET LOCAL ROLE uniguide_public_ro;"))
    with pytest.raises(ProgrammingError):
        db_session.execute(text("DELETE FROM published_institutions;"))
    db_session.rollback()

    db_session.execute(text("SET LOCAL ROLE uniguide_public_ro;"))
    with pytest.raises(ProgrammingError):
        db_session.execute(text("DROP VIEW published_institutions;"))
    db_session.rollback()

    for priv_tbl in ("audit_events", "user_sessions", "change_log"):
        db_session.execute(text("SET LOCAL ROLE uniguide_public_ro;"))
        with pytest.raises(ProgrammingError):
            db_session.execute(text(f"SELECT COUNT(*) FROM {priv_tbl};"))
        db_session.rollback()

    db_session.execute(text("SET LOCAL ROLE uniguide_public_ro;"))
    assert db_session.execute(text("SELECT has_classification_caveat FROM published_institutions WHERE institution_id = :id"), {"id": i_pub_id}).scalar_one() is True
    assert db_session.execute(text("SELECT COUNT(*) FROM published_institutions WHERE institution_id = :id"), {"id": i_susp_id}).scalar_one() == 0
    assert db_session.execute(text("SELECT is_campus_unresolved FROM published_program_offerings WHERE offering_id = :id"), {"id": off_id}).scalar_one() is True
    assert db_session.execute(text("SELECT COUNT(*) FROM published_current_admissions WHERE cycle_id = :id"), {"id": a_cur_id}).scalar_one() == 1
    assert db_session.execute(text("SELECT COUNT(*) FROM published_current_admissions WHERE cycle_id = :id"), {"id": a_stale_id}).scalar_one() == 0
    assert db_session.execute(text("SELECT effective_admission_state FROM published_historical_admissions WHERE cycle_id = :id"), {"id": a_stale_id}).scalar_one() == "stale_open_claim"
    assert db_session.execute(text("SELECT COUNT(*) FROM published_current_fee_schedules WHERE schedule_id = :id"), {"id": f_cur_id}).scalar_one() == 1
    assert db_session.execute(text("SELECT fee_freshness_label FROM published_historical_fee_schedules WHERE schedule_id = :id"), {"id": f_hist_id}).scalar_one() == "historical"

    tiers = dict(db_session.execute(text("SELECT program_title, publication_accreditation_tier FROM published_accreditations WHERE accreditation_body_id = :b"), {"b": body_id}).all())
    assert tiers["BS 2024-2027"] == "currently_accredited"
    assert tiers["BS 2024-2025"] == "accredited_historical_bound_warning"
    assert tiers["BS Undated"] == "accredited_undated_caution"
    assert tiers["BS Conditional"] == "conditional_or_in_process"
    assert "BS Expired" not in tiers
    db_session.rollback()
