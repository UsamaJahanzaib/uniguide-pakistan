"""SQLAlchemy 2.0 DeclarativeBase with common publication & provenance mixins."""

from datetime import datetime
import uuid

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class PublicationWorkflowMixin:
    """Adds publication workflow columns and two-person DB approval constraint."""

    publication_state: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="draft",
        server_default="draft",
    )
    submitted_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id", ondelete="RESTRICT"),
        nullable=True,
    )
    approved_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.user_id", ondelete="RESTRICT"),
        nullable=True,
    )
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    @classmethod
    def workflow_constraints(cls, prefix: str) -> tuple:
        return (
            CheckConstraint(
                "publication_state IN ('draft', 'submitted', 'approved', 'published', 'rejected', 'archived')",
                name=f"chk_{prefix}_pub_state",
            ),
            CheckConstraint(
                "submitted_by IS NULL OR approved_by IS NULL OR submitted_by <> approved_by",
                name=f"chk_{prefix}_two_person_approval",
            ),
            CheckConstraint(
                "publication_state NOT IN ('approved', 'published') OR (approved_by IS NOT NULL AND approved_at IS NOT NULL)",
                name=f"chk_{prefix}_approval_metadata",
            ),
        )


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
