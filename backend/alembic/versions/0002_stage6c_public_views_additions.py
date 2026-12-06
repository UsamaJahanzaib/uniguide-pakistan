"""Stage 6C Public Views Additions: published_eligibility_rules and published_fee_components
with SELECT granted strictly to uniguide_public_ro.

Revision ID: 0002_stage6c_public_views
Revises: 0001_stage6b_baseline
Create Date: 2026-12-02
"""
from typing import Sequence, Union
from alembic import op

revision: str = "0002_stage6c_public_views"
down_revision: Union[str, None] = "0001_stage6b_baseline"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
    CREATE OR REPLACE VIEW published_eligibility_rules AS
    SELECT
        e.rule_id, e.institution_id, e.offering_id, e.scope_type,
        e.academic_session, e.applicant_qualification, e.minimum_marks_percent,
        e.minimum_grade, e.entry_test_name, e.entry_test_minimum,
        e.entry_test_weight_percent, e.official_wording, e.structured_criteria,
        e.source_url, e.verification_status, e.retrieved_at
    FROM eligibility_rules e
    JOIN published_institutions pi ON e.institution_id = pi.institution_id
    WHERE e.publication_state = 'published'
      AND e.verification_status = 'official_listed';

    CREATE OR REPLACE VIEW published_fee_components AS
    SELECT
        fc.component_id, fc.schedule_id, fc.component_type,
        fc.amount, fc.currency, fc.is_refundable
    FROM fee_components fc
    JOIN fee_schedules fs ON fc.schedule_id = fs.schedule_id
    JOIN published_institutions pi ON fs.institution_id = pi.institution_id
    WHERE fs.publication_state = 'published'
      AND fs.verification_status = 'official_listed';

    GRANT SELECT ON published_eligibility_rules, published_fee_components TO uniguide_public_ro;
    """)


def downgrade() -> None:
    op.execute("DROP VIEW IF EXISTS published_fee_components;")
    op.execute("DROP VIEW IF EXISTS published_eligibility_rules;")
