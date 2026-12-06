"""Regulatory models: accreditation bodies, program accreditations, PQR qualifications, recognition records."""

from datetime import date, datetime
import uuid

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Index, SmallInteger, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, PublicationWorkflowMixin, TimestampMixin


class AccreditationBody(Base):
    __tablename__ = "accreditation_bodies"

    record_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    authority_code: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    acronym: Mapped[str] = mapped_column(Text, nullable=False)
    official_website_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    directory_url: Mapped[str | None] = mapped_column(Text, nullable=True)


class ProgramAccreditation(Base, PublicationWorkflowMixin, TimestampMixin):
    __tablename__ = "program_accreditations"
    __table_args__ = (
        CheckConstraint("validity_precision IN ('exact_date', 'year_end', 'batch_bound', 'undated')", name="chk_acc_val_prec"),
        *PublicationWorkflowMixin.workflow_constraints("acc"),
        Index("idx_acc_inst_status", "matched_institution_id", "status_normalized"),
        Index("idx_acc_valid_to", "valid_to_date"),
    )

    record_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    accreditation_body_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("accreditation_bodies.record_id", ondelete="RESTRICT"), nullable=False)
    authority_acronym: Mapped[str] = mapped_column(Text, nullable=False)
    raw_institution_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    matched_institution_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=True)
    matched_campus_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("campuses.record_id", ondelete="RESTRICT"), nullable=True)
    program_title: Mapped[str | None] = mapped_column(Text, nullable=True)
    qualification_level: Mapped[str | None] = mapped_column(Text, nullable=True)
    status_normalized: Mapped[str] = mapped_column(Text, nullable=False)
    status_as_published: Mapped[str | None] = mapped_column(Text, nullable=True)
    valid_from_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    valid_to_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    validity_precision: Mapped[str] = mapped_column(Text, nullable=False, default="undated", server_default="undated")
    batch_from: Mapped[str | None] = mapped_column(Text, nullable=True)
    batch_to: Mapped[str | None] = mapped_column(Text, nullable=True)
    session_start: Mapped[str | None] = mapped_column(Text, nullable=True)
    session_end: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    verification_status: Mapped[str] = mapped_column(Text, nullable=False)
    retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Qualification(Base, PublicationWorkflowMixin, TimestampMixin):
    __tablename__ = "qualifications"
    __table_args__ = (
        CheckConstraint("nqf_level IS NULL OR (nqf_level BETWEEN 1 AND 8)", name="chk_qual_nqf"),
        CheckConstraint("qualification_scope IN ('hec_level_7_8_noc', 'hec_pqr_full', 'regulatory_council_qualification')", name="chk_qual_scope"),
        *PublicationWorkflowMixin.workflow_constraints("qual"),
        Index("idx_qual_inst", "matched_institution_id"),
    )

    record_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    sr_no: Mapped[str | None] = mapped_column(Text, nullable=True)
    university_or_campus_raw: Mapped[str] = mapped_column(Text, nullable=False)
    matched_institution_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=True)
    matched_campus_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("campuses.record_id", ondelete="RESTRICT"), nullable=True)
    qualification_level: Mapped[str | None] = mapped_column(Text, nullable=True)
    nqf_level: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    pqr_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    qualification_scope: Mapped[str] = mapped_column(Text, nullable=False, default="hec_level_7_8_noc", server_default="hec_level_7_8_noc")
    program_title: Mapped[str | None] = mapped_column(Text, nullable=True)
    noc_status: Mapped[str | None] = mapped_column(Text, nullable=True)
    with_effect_from: Mapped[str | None] = mapped_column(Text, nullable=True)
    date_of_issue: Mapped[str | None] = mapped_column(Text, nullable=True)
    valid_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    valid_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    source_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("sources.source_id", ondelete="RESTRICT"), nullable=True)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    verification_status: Mapped[str] = mapped_column(Text, nullable=False)
    retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class RecognitionRecord(Base):
    __tablename__ = "recognition_records"
    __table_args__ = (
        CheckConstraint("entity_type IN ('institution', 'campus')", name="chk_recog_entity_type"),
        CheckConstraint("recognition_status IN ('recognized', 'restricted', 'suspended', 'not_applicable', 'unverified')", name="chk_recog_status"),
    )

    recognition_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    entity_type: Mapped[str] = mapped_column(Text, nullable=False)
    institution_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=False)
    campus_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("campuses.record_id", ondelete="RESTRICT"), nullable=True)
    recognition_authority: Mapped[str] = mapped_column(Text, nullable=False)
    recognition_type: Mapped[str] = mapped_column(Text, nullable=False)
    recognition_status: Mapped[str] = mapped_column(Text, nullable=False)
    entity_classification: Mapped[str] = mapped_column(Text, nullable=False)
    operational_status: Mapped[str] = mapped_column(Text, nullable=False)
    verification_status: Mapped[str] = mapped_column(Text, nullable=False)
    record_origin: Mapped[str] = mapped_column(Text, nullable=False)
    valid_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    valid_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
