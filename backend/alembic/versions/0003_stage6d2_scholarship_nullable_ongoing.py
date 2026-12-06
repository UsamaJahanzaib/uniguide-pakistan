"""Stage 6D.2: Make scholarships.is_ongoing nullable BOOLEAN (unknown=NULL) and expose availability_status in published_scholarships.

Revision ID: 0003_stage6d2_scholarship_ongoing
Revises: 0002_stage6c_public_views
Create Date: 2026-12-02
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0003_stage6d2_scholarships"
down_revision: Union[str, None] = "0002_stage6c_public_views"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("scholarships", "is_ongoing", existing_type=sa.Boolean(), nullable=True, server_default=None)
    op.execute("DROP VIEW IF EXISTS published_scholarships;")
    op.execute("""
    CREATE OR REPLACE VIEW published_scholarships AS
    SELECT
        s.scholarship_id, s.institution_id, s.name, s.scholarship_type,
        s.description, s.coverage_description,
        s.is_ongoing,
        CASE
            WHEN s.is_ongoing IS TRUE THEN 'ongoing'
            WHEN s.is_ongoing IS FALSE THEN 'closed_or_one_time'
            ELSE 'unknown'
        END AS availability_status,
        TRUE AS requires_portal_deadline_verification,
        s.source_url, s.retrieved_at
    FROM scholarships s
    JOIN published_institutions pi ON s.institution_id = pi.institution_id
    WHERE s.publication_state = 'published';
    GRANT SELECT ON published_scholarships TO uniguide_public_ro;
    """)


def downgrade() -> None:
    op.execute("DROP VIEW IF EXISTS published_scholarships;")
    op.execute("""
    CREATE OR REPLACE VIEW published_scholarships AS
    SELECT
        s.scholarship_id, s.institution_id, s.name, s.scholarship_type,
        s.description, s.coverage_description,
        TRUE AS requires_portal_deadline_verification,
        s.source_url, s.retrieved_at
    FROM scholarships s
    JOIN published_institutions pi ON s.institution_id = pi.institution_id
    WHERE s.publication_state = 'published';
    GRANT SELECT ON published_scholarships TO uniguide_public_ro;
    """)
    op.execute("UPDATE scholarships SET is_ongoing = FALSE WHERE is_ongoing IS NULL;")
    op.alter_column("scholarships", "is_ongoing", existing_type=sa.Boolean(), nullable=False, server_default=sa.text("true"))
