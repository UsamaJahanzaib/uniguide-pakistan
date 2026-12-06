"""Database, Alembic, constraint, historical versioning, and JSONB tests."""

from datetime import datetime, timezone
import uuid

from alembic import command
import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError, IntegrityError

from app.models.academics import EligibilityRule, FeeComponent, FeeSchedule, Program, ProgramOffering
from app.models.auth import AuditEvent
from app.models.institutions import Campus, Institution
from tests.conftest import get_alembic_config


def test_alembic_downgrade_and_reupgrade():
    cfg = get_alembic_config()
    command.downgrade(cfg, "base")
    command.upgrade(cfg, "head")


def test_sqlalchemy_models_match_alembic_head(db_session):
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext
    from app.db.base import Base

    mc = MigrationContext.configure(db_session.connection())
    diffs = compare_metadata(mc, Base.metadata)
    assert diffs == [], f"Schema drift detected: {diffs}"


def test_foreign_key_constraints(db_session):
    bad_campus = Campus(
        record_id=uuid.uuid4(),
        parent_institution_id=uuid.uuid4(),  # nonexistent institution
        official_name="Orphan Campus",
        normalized_name="Orphan Campus",
        campus_type="sub_campus",
        campus_record_origin="stage1_hec_directory",
        province_territory="ICT",
        hec_recognition_status="recognized",
        operational_status="active",
    )
    db_session.add(bad_campus)
    with pytest.raises(IntegrityError):
        db_session.flush()
    db_session.rollback()


def test_unique_constraints_and_nullable_campus_and_jsonb(db_session):
    inst = Institution(
        record_id=uuid.uuid4(),
        canonical_name="Test Engineering University",
        official_name_as_published="Test Engineering University",
        slug=f"test-eng-{uuid.uuid4().hex[:8]}",
        sector="public",
        institution_type="university",
        province_territory="Punjab",
        operational_status="active",
        verification_status="official_listed",
    )
    db_session.add(inst)
    db_session.flush()

    # Duplicate slug fails
    dup_inst = Institution(
        record_id=uuid.uuid4(),
        canonical_name="Dup",
        official_name_as_published="Dup",
        slug=inst.slug,
        sector="public",
        institution_type="university",
        province_territory="Punjab",
        operational_status="active",
        verification_status="official_listed",
    )
    db_session.add(dup_inst)
    with pytest.raises(IntegrityError):
        db_session.flush()
    db_session.rollback()

    # Re-add clean inst + program + nullable campus offering + JSONB eligibility
    db_session.add(inst)
    db_session.flush()
    prog = Program(
        program_id=uuid.uuid4(),
        institution_id=inst.record_id,
        official_title="BS Computer Science",
        normalized_title="bs computer science",
        level="undergraduate",
        mode="on_campus",
        verification_status="official_listed",
    )
    db_session.add(prog)
    db_session.flush()

    off = ProgramOffering(
        offering_id=uuid.uuid4(),
        program_id=prog.program_id,
        campus_id=None,  # Nullable unresolved campus
        institution_id=inst.record_id,
        raw_campus_name="Unverified Site",
        campus_resolution_status="unresolved_campus",
        mode="on_campus",
        verification_status="official_listed",
    )
    db_session.add(off)
    db_session.flush()

    elig = EligibilityRule(
        rule_id=uuid.uuid4(),
        institution_id=inst.record_id,
        offering_id=off.offering_id,
        scope_type="offering_specific",
        official_wording="HSSC >= 60%",
        structured_criteria={"minimum_marks_percent": 60.0, "required_subjects": ["Mathematics", "Physics"]},
        source_url="https://example.edu.pk/eligibility",
        verification_status="official_listed",
    )
    db_session.add(elig)
    db_session.commit()

    # Query JSONB field
    cnt = db_session.execute(
        text("SELECT COUNT(*) FROM eligibility_rules WHERE rule_id = :rid AND structured_criteria @> '{\"minimum_marks_percent\": 60.0}'::jsonb"),
        {"rid": elig.rule_id},
    ).scalar_one()
    assert cnt == 1


def test_historical_fee_versioning_and_append_only_audit_events(db_session):
    inst = Institution(
        record_id=uuid.uuid4(),
        canonical_name="Fee History Uni",
        official_name_as_published="Fee History Uni",
        slug=f"fee-hist-{uuid.uuid4().hex[:8]}",
        sector="public",
        institution_type="university",
        province_territory="ICT",
        operational_status="active",
        verification_status="official_listed",
    )
    db_session.add(inst)
    db_session.flush()

    f_old = FeeSchedule(
        schedule_id=uuid.uuid4(),
        institution_id=inst.record_id,
        academic_session="2024-2025",
        session_start_year=2024,
        session_end_year=2025,
        is_session_dated=True,
        currency="PKR",
        billing_basis="per_semester",
        verification_status="official_listed",
    )
    f_new = FeeSchedule(
        schedule_id=uuid.uuid4(),
        institution_id=inst.record_id,
        academic_session="2026-2027",
        session_start_year=2026,
        session_end_year=2027,
        is_session_dated=True,
        currency="PKR",
        billing_basis="per_semester",
        verification_status="official_listed",
    )
    db_session.add_all([f_old, f_new])
    db_session.flush()
    db_session.add(FeeComponent(component_id=uuid.uuid4(), schedule_id=f_old.schedule_id, component_type="tuition", amount=50000, currency="PKR"))
    db_session.add(FeeComponent(component_id=uuid.uuid4(), schedule_id=f_new.schedule_id, component_type="tuition", amount=65000, currency="PKR"))

    evt = AuditEvent(event_id=uuid.uuid4(), actor_role="admin", action="SUBMIT")
    db_session.add(evt)
    db_session.commit()

    # Append-only trigger blocks UPDATE and DELETE on audit_events
    with pytest.raises(DBAPIError):
        db_session.execute(text("UPDATE audit_events SET action = 'APPROVE' WHERE event_id = :eid"), {"eid": evt.event_id})
    db_session.rollback()

    with pytest.raises(DBAPIError):
        db_session.execute(text("DELETE FROM audit_events WHERE event_id = :eid"), {"eid": evt.event_id})
    db_session.rollback()
