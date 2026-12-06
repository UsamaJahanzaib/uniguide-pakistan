"""Stage 20: Add review_proposals table for national data reconciliation and human review.

Revision ID: 0006_stage20_review_proposals
Revises: 0005_stage9b_app_role
Create Date: 2026-12-06
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0006_stage20_review_proposals"
down_revision: Union[str, None] = "0005_stage9b_app_role"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "review_proposals",
        sa.Column("proposal_id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("queue_type", sa.Text(), nullable=False),
        sa.Column("entity_type", sa.Text(), nullable=False),
        sa.Column("entity_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("institution_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("institution_name", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("previous_value", postgresql.JSONB(), nullable=True),
        sa.Column("proposed_value", postgresql.JSONB(), nullable=False),
        sa.Column("source_url", sa.Text(), nullable=False),
        sa.Column("academic_session", sa.Text(), nullable=True),
        sa.Column("evidence_status", sa.Text(), nullable=False, server_default="NEEDS_MANUAL_VERIFICATION"),
        sa.Column("proposal_state", sa.Text(), nullable=False, server_default="submitted"),
        sa.Column("submitted_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=False),
        sa.Column("reviewed_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=True),
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=True),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("review_notes", sa.Text(), nullable=True),
        sa.Column("rejection_reason", sa.Text(), nullable=True),
        sa.CheckConstraint(
            "proposal_state IN ('submitted', 'in_review', 'correction_requested', 'approved', 'rejected')",
            name="chk_rp_state",
        ),
        sa.CheckConstraint("submitted_by <> approved_by", name="chk_rp_two_person_approval"),
        sa.CheckConstraint(
            "proposal_state <> 'approved' OR (approved_by IS NOT NULL AND approved_at IS NOT NULL)",
            name="chk_rp_approval_metadata",
        ),
    )
    op.create_index("idx_rp_queue_state", "review_proposals", ["queue_type", "proposal_state"])


def downgrade() -> None:
    op.drop_index("idx_rp_queue_state", table_name="review_proposals")
    op.drop_table("review_proposals")
