"""Stage 8A: Add entity_revisions table for non-destructive revision staging of published entities.

Revision ID: 0004_stage8a_entity_revisions
Revises: 0003_stage6d2_scholarships
Create Date: 2026-12-02
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0004_stage8a_entity_revisions"
down_revision: Union[str, None] = "0003_stage6d2_scholarships"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "entity_revisions",
        sa.Column("revision_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("entity_type", sa.Text(), nullable=False),
        sa.Column("entity_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("proposed_changes", postgresql.JSONB(), nullable=False),
        sa.Column("revision_state", sa.Text(), nullable=False, server_default="submitted"),
        sa.Column("submitted_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=False),
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=True),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source_url", sa.Text(), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.CheckConstraint("revision_state IN ('submitted', 'approved', 'published', 'rejected')", name="chk_rev_state"),
        sa.CheckConstraint("submitted_by <> approved_by", name="chk_rev_two_person_approval"),
        sa.CheckConstraint(
            "revision_state NOT IN ('approved', 'published') OR (approved_by IS NOT NULL AND approved_at IS NOT NULL)",
            name="chk_rev_approval_metadata",
        ),
    )
    op.create_index("idx_rev_entity", "entity_revisions", ["entity_type", "entity_id"])


def downgrade() -> None:
    op.drop_index("idx_rev_entity", table_name="entity_revisions")
    op.drop_table("entity_revisions")
