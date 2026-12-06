"""Stage 6B Production Baseline: 23 tables, constraints, GIN/FK indexes,
10 publication views, append-only audit_events trigger, and uniguide_public_ro grants.

Revision ID: 0001_stage6b_baseline
Revises:
Create Date: 2026-12-02
"""
from typing import Sequence, Union

from alembic import op

from app.db.base import Base
import app.models  # noqa: F401

revision: str = "0001_stage6b_baseline"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

VIEWS_SQL = """
CREATE OR REPLACE VIEW published_institutions AS
SELECT
    i.record_id AS institution_id, i.canonical_name, i.official_name_as_published,
    i.short_name, i.slug, i.sector, i.institution_type,
    (i.institution_type = 'classification_pending') AS has_classification_caveat,
    i.province_territory, i.city, i.chartered_by, i.operational_status,
    i.verification_status, i.official_website_url, i.detail_source_url, i.retrieved_at
FROM institutions i
WHERE i.operational_status = 'active'
  AND i.verification_status = 'official_listed'
  AND i.publication_state = 'published';

CREATE OR REPLACE VIEW published_campuses AS
SELECT
    c.record_id AS campus_id, c.parent_institution_id AS institution_id,
    c.official_name, c.normalized_name, c.campus_type, c.campus_record_origin,
    c.province_territory, c.city, c.hec_recognition_status, c.operational_status, c.is_main_campus,
    CASE
        WHEN c.is_main_campus = FALSE AND c.hec_recognition_status = 'recognized' AND c.operational_status = 'active'
            THEN 'verified_hec_recognized_campus'
        WHEN c.is_main_campus = TRUE AND c.campus_record_origin = 'documented_stage3_main_campus' AND c.operational_status = 'active'
            THEN 'documented_main_campus_parent_hec_listed'
        ELSE 'unverified_placeholder'
    END AS publication_campus_label
FROM campuses c
JOIN published_institutions pi ON c.parent_institution_id = pi.institution_id
WHERE c.publication_state = 'published'
  AND (
      (c.is_main_campus = FALSE AND c.hec_recognition_status = 'recognized' AND c.operational_status = 'active')
      OR (c.is_main_campus = TRUE AND c.campus_record_origin = 'documented_stage3_main_campus' AND c.operational_status = 'active')
  );

CREATE OR REPLACE VIEW published_programs AS
SELECT
    p.program_id, p.institution_id, p.department_id, p.official_title, p.normalized_title,
    p.award_title, p.discipline_broad, p.discipline_specific, p.level, p.mode,
    p.duration_years, p.credit_hours, p.official_program_url, p.verification_status, p.retrieved_at
FROM programs p
JOIN published_institutions pi ON p.institution_id = pi.institution_id
WHERE p.verification_status = 'official_listed'
  AND p.publication_state = 'published';

CREATE OR REPLACE VIEW published_program_offerings AS
SELECT
    o.offering_id, o.program_id, o.campus_id, o.institution_id,
    o.raw_campus_name, o.campus_resolution_status,
    (o.campus_id IS NULL) AS is_campus_unresolved,
    o.mode, o.study_shift, o.catalog_status, o.official_url, o.verification_status, o.retrieved_at
FROM program_offerings o
JOIN published_programs pp ON o.program_id = pp.program_id
WHERE o.verification_status = 'official_listed'
  AND o.publication_state = 'published';

CREATE OR REPLACE VIEW published_accreditations AS
SELECT
    pa.record_id AS accreditation_id, pa.accreditation_body_id, pa.authority_acronym,
    pa.matched_institution_id AS institution_id, pa.matched_campus_id AS campus_id,
    pa.program_title, pa.qualification_level, pa.status_normalized, pa.status_as_published,
    pa.valid_from_date, pa.valid_to_date, pa.validity_precision,
    pa.batch_from, pa.batch_to, pa.session_start, pa.session_end,
    CASE
        WHEN pa.status_normalized IN ('compliant_listed', 'recognized_college')
            THEN 'listed_non_accredited'
        WHEN pa.status_normalized IN ('conditional_or_provisional', 'zero_or_interim_phase', 'reaccreditation', 'under_process', 'noc_issued')
            THEN 'conditional_or_in_process'
        WHEN pa.valid_to_date IS NULL
            THEN 'accredited_undated_caution'
        WHEN pa.valid_to_date < CURRENT_DATE
            THEN 'accredited_historical_bound_warning'
        ELSE 'currently_accredited'
    END AS publication_accreditation_tier,
    pa.source_url, pa.verification_status, pa.retrieved_at
FROM program_accreditations pa
WHERE pa.publication_state = 'published'
  AND pa.status_normalized NOT IN (
      'not_accredited', 'fake_unrecognized', 'expired',
      'suspended_or_stopped', 'noc_declined_or_withdrawn', 'needs_review', 'unknown'
  )
  AND pa.verification_status != 'expired';

CREATE OR REPLACE VIEW published_current_admissions AS
SELECT
    a.cycle_id, a.institution_id, a.offering_id, a.academic_session, a.cycle_name,
    a.application_open_date, a.application_deadline_date, a.test_date,
    a.admission_status AS source_admission_status,
    'currently_open'::TEXT AS effective_admission_state,
    a.source_url, a.retrieved_at
FROM admission_cycles a
JOIN published_institutions pi ON a.institution_id = pi.institution_id
WHERE a.publication_state = 'published'
  AND a.admission_status = 'open'
  AND a.application_deadline_date IS NOT NULL
  AND a.application_deadline_date >= CURRENT_DATE
  AND (a.application_open_date IS NULL OR a.application_open_date <= CURRENT_DATE);

CREATE OR REPLACE VIEW published_historical_admissions AS
SELECT
    a.cycle_id, a.institution_id, a.offering_id, a.academic_session, a.cycle_name,
    a.application_open_date, a.application_deadline_date, a.test_date,
    a.admission_status AS source_admission_status,
    CASE
        WHEN a.admission_status = 'open' AND a.application_deadline_date < CURRENT_DATE THEN 'stale_open_claim'
        WHEN a.admission_status = 'open' AND a.application_deadline_date IS NULL THEN 'unknown_undated'
        WHEN a.admission_status = 'announced' AND (a.application_deadline_date IS NULL OR a.application_deadline_date >= CURRENT_DATE) THEN 'upcoming'
        WHEN a.admission_status = 'closed' THEN 'closed'
        ELSE 'not_announced_or_stale'
    END AS effective_admission_state,
    a.source_url, a.retrieved_at
FROM admission_cycles a
JOIN published_institutions pi ON a.institution_id = pi.institution_id
WHERE a.publication_state = 'published'
  AND NOT (
      a.admission_status = 'open'
      AND a.application_deadline_date IS NOT NULL
      AND a.application_deadline_date >= CURRENT_DATE
      AND (a.application_open_date IS NULL OR a.application_open_date <= CURRENT_DATE)
  );

CREATE OR REPLACE VIEW published_current_fee_schedules AS
SELECT
    fs.schedule_id, fs.institution_id, fs.offering_id, fs.academic_session,
    fs.session_start_year, fs.session_end_year, fs.applicant_category,
    fs.currency, fs.billing_basis, fs.source_url, fs.verification_status, fs.retrieved_at
FROM fee_schedules fs
JOIN published_institutions pi ON fs.institution_id = pi.institution_id
WHERE fs.publication_state = 'published'
  AND fs.verification_status = 'official_listed'
  AND fs.is_session_dated = TRUE
  AND fs.session_end_year >= EXTRACT(YEAR FROM CURRENT_DATE)::SMALLINT;

CREATE OR REPLACE VIEW published_historical_fee_schedules AS
SELECT
    fs.schedule_id, fs.institution_id, fs.offering_id, fs.academic_session,
    fs.session_start_year, fs.session_end_year, fs.applicant_category,
    fs.currency, fs.billing_basis,
    CASE
        WHEN fs.is_session_dated = FALSE THEN 'undated_uncertain'
        ELSE 'historical'
    END AS fee_freshness_label,
    fs.source_url, fs.verification_status, fs.retrieved_at
FROM fee_schedules fs
JOIN published_institutions pi ON fs.institution_id = pi.institution_id
WHERE fs.publication_state = 'published'
  AND fs.verification_status = 'official_listed'
  AND (
      fs.is_session_dated = FALSE
      OR fs.session_end_year < EXTRACT(YEAR FROM CURRENT_DATE)::SMALLINT
  );

CREATE OR REPLACE VIEW published_scholarships AS
SELECT
    s.scholarship_id, s.institution_id, s.name, s.scholarship_type,
    s.description, s.coverage_description,
    TRUE AS requires_portal_deadline_verification,
    s.source_url, s.retrieved_at
FROM scholarships s
JOIN published_institutions pi ON s.institution_id = pi.institution_id
WHERE s.publication_state = 'published';
"""


def upgrade() -> None:
    bind = op.get_bind()
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm;")
    baseline_tables = [t for t in Base.metadata.sorted_tables if t.name != "entity_revisions"]
    Base.metadata.create_all(bind=bind, tables=baseline_tables)

    # Append-only protection on audit_events
    op.execute("""
    CREATE OR REPLACE FUNCTION prevent_audit_events_mutation()
    RETURNS TRIGGER AS $$
    BEGIN
        RAISE EXCEPTION 'audit_events is append-only; UPDATE and DELETE are prohibited';
    END;
    $$ LANGUAGE plpgsql;

    CREATE TRIGGER trg_audit_events_no_update_delete
    BEFORE UPDATE OR DELETE ON audit_events
    FOR EACH ROW EXECUTE FUNCTION prevent_audit_events_mutation();
    """)

    op.execute(VIEWS_SQL)

    # Create uniguide_public_ro role if missing and restrict strictly to published_* views
    op.execute("""
    DO $$
    BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'uniguide_public_ro') THEN
            CREATE ROLE uniguide_public_ro NOLOGIN;
        END IF;
    END$$;
    REVOKE ALL ON ALL TABLES IN SCHEMA public FROM uniguide_public_ro;
    GRANT USAGE ON SCHEMA public TO uniguide_public_ro;
    GRANT SELECT ON
        published_institutions, published_campuses, published_programs,
        published_program_offerings, published_accreditations,
        published_current_admissions, published_historical_admissions,
        published_current_fee_schedules, published_historical_fee_schedules,
        published_scholarships
    TO uniguide_public_ro;
    """)


def downgrade() -> None:
    for view in (
        "published_scholarships",
        "published_historical_fee_schedules",
        "published_current_fee_schedules",
        "published_historical_admissions",
        "published_current_admissions",
        "published_accreditations",
        "published_program_offerings",
        "published_programs",
        "published_campuses",
        "published_institutions",
    ):
        op.execute(f"DROP VIEW IF EXISTS {view};")

    op.execute("DROP TRIGGER IF EXISTS trg_audit_events_no_update_delete ON audit_events;")
    op.execute("DROP FUNCTION IF EXISTS prevent_audit_events_mutation();")
    baseline_tables = [t for t in Base.metadata.sorted_tables if t.name != "entity_revisions"]
    Base.metadata.drop_all(bind=op.get_bind(), tables=baseline_tables)
