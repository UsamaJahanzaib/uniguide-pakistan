"""Provenance and governance models: sources, fact_verifications, change_log."""

from datetime import datetime
import uuid

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Source(Base):
    __tablename__ = "sources"
    __table_args__ = (
        UniqueConstraint("authority_name", "source_url", name="uq_sources_auth_url"),
    )

    source_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    authority_name: Mapped[str] = mapped_column(Text, nullable=False)
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    stage_origin: Mapped[str] = mapped_column(Text, nullable=False)


class FactVerification(Base):
    __tablename__ = "fact_verifications"
    __table_args__ = (
        Index("idx_fv_entity", "entity_type", "entity_id"),
    )

    verification_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_type: Mapped[str] = mapped_column(Text, nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    verification_status: Mapped[str] = mapped_column(Text, nullable=False)
    source_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("sources.source_id", ondelete="RESTRICT"), nullable=True)
    verified_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=True)
    verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)


class ChangeLog(Base):
    __tablename__ = "change_log"
    __table_args__ = (
        Index("idx_changelog_entity", "entity_type", "entity_id"),
    )

    change_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_type: Mapped[str] = mapped_column(Text, nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    field_name: Mapped[str] = mapped_column(Text, nullable=False)
    old_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    new_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    changed_by: Mapped[str] = mapped_column(Text, nullable=False)
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)


class EntityRevision(Base):
    """Staged revision for an already-published entity; keeps live published row unchanged until approved & published."""
    __tablename__ = "entity_revisions"
    __table_args__ = (
        CheckConstraint("revision_state IN ('submitted', 'approved', 'published', 'rejected')", name="chk_rev_state"),
        CheckConstraint("submitted_by <> approved_by", name="chk_rev_two_person_approval"),
        CheckConstraint(
            "revision_state NOT IN ('approved', 'published') OR (approved_by IS NOT NULL AND approved_at IS NOT NULL)",
            name="chk_rev_approval_metadata",
        ),
        Index("idx_rev_entity", "entity_type", "entity_id"),
    )

    revision_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_type: Mapped[str] = mapped_column(Text, nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    proposed_changes: Mapped[dict] = mapped_column(JSONB, nullable=False)
    revision_state: Mapped[str] = mapped_column(Text, nullable=False, default="submitted")
    submitted_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=False)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)


class ReviewProposal(Base):
    """Pre-import national data reconciliation and human-review proposal queue."""
    __tablename__ = "review_proposals"
    __table_args__ = (
        CheckConstraint(
            "proposal_state IN ('submitted', 'in_review', 'correction_requested', 'approved', 'rejected')",
            name="chk_rp_state",
        ),
        CheckConstraint(
            "governance_policy IN ('TWO_PERSON', 'SINGLE_OWNER')",
            name="chk_rp_gov_policy",
        ),
        CheckConstraint(
            "governance_policy = 'SINGLE_OWNER' OR submitted_by <> approved_by",
            name="chk_rp_two_person_approval",
        ),
        CheckConstraint(
            "proposal_state <> 'approved' OR (approved_by IS NOT NULL AND approved_at IS NOT NULL)",
            name="chk_rp_approval_metadata",
        ),
        Index("idx_rp_queue_state", "queue_type", "proposal_state"),
    )

    proposal_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    queue_type: Mapped[str] = mapped_column(Text, nullable=False)
    entity_type: Mapped[str] = mapped_column(Text, nullable=False)
    entity_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    institution_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    institution_name: Mapped[str] = mapped_column(Text, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    previous_value: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    proposed_value: Mapped[dict] = mapped_column(JSONB, nullable=False)
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    academic_session: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_status: Mapped[str] = mapped_column(Text, nullable=False, default="NEEDS_MANUAL_VERIFICATION")
    governance_policy: Mapped[str] = mapped_column(Text, nullable=False, default="TWO_PERSON", server_default="TWO_PERSON")
    proposal_state: Mapped[str] = mapped_column(Text, nullable=False, default="submitted")
    submitted_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=False)
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=True)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.user_id", ondelete="RESTRICT"), nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    review_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
