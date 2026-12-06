"""Institution, alias, campus, department, and affiliated-college models."""

from datetime import date, datetime
import uuid

from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, ForeignKey, Index, Integer, Numeric, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, PublicationWorkflowMixin, TimestampMixin


class Institution(Base, PublicationWorkflowMixin, TimestampMixin):
    __tablename__ = "institutions"
    __table_args__ = (
        CheckConstraint("sector IN ('public', 'private')", name="chk_inst_sector"),
        CheckConstraint("operational_status IN ('active', 'suspended')", name="chk_inst_op_status"),
        CheckConstraint("verification_status IN ('official_listed', 'needs_review', 'expired')", name="chk_inst_ver_status"),
        *PublicationWorkflowMixin.workflow_constraints("inst"),
        Index("idx_inst_canonical_trgm", "canonical_name", postgresql_using="gin", postgresql_ops={"canonical_name": "gin_trgm_ops"}),
    )

    record_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    directory_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    canonical_name: Mapped[str] = mapped_column(Text, nullable=False)
    official_name_as_published: Mapped[str] = mapped_column(Text, nullable=False)
    short_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    slug: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    sector: Mapped[str] = mapped_column(Text, nullable=False)
    institution_type: Mapped[str] = mapped_column(Text, nullable=False)
    province_territory: Mapped[str] = mapped_column(Text, nullable=False)
    city: Mapped[str | None] = mapped_column(Text, nullable=True)
    chartered_by: Mapped[str | None] = mapped_column(Text, nullable=True)
    operational_status: Mapped[str] = mapped_column(Text, nullable=False)
    verification_status: Mapped[str] = mapped_column(Text, nullable=False)
    official_website_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    detail_source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class InstitutionAlias(Base):
    __tablename__ = "institution_aliases"
    __table_args__ = (
        UniqueConstraint("institution_id", "alias_name", name="uq_institution_alias"),
        Index("idx_alias_institution_id", "institution_id"),
    )

    alias_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    institution_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=False)
    alias_name: Mapped[str] = mapped_column(Text, nullable=False)
    alias_type: Mapped[str] = mapped_column(Text, nullable=False, default="common_name")


class Campus(Base, PublicationWorkflowMixin, TimestampMixin):
    __tablename__ = "campuses"
    __table_args__ = (
        UniqueConstraint("parent_institution_id", "normalized_name", name="uq_campus_parent_norm"),
        CheckConstraint("campus_type IN ('main_campus', 'sub_campus', 'constituent', 'study_center', 'other')", name="chk_camp_type"),
        CheckConstraint("campus_record_origin IN ('stage1_hec_directory', 'documented_stage3_main_campus', 'synthesized_main_campus_placeholder')", name="chk_camp_origin"),
        CheckConstraint("hec_recognition_status IN ('recognized', 'restricted', 'suspended', 'not_applicable', 'unverified')", name="chk_camp_hec_status"),
        CheckConstraint("operational_status IN ('active', 'closed', 'merged', 'upgraded', 'unknown', 'suspended')", name="chk_camp_op_status"),
        *PublicationWorkflowMixin.workflow_constraints("camp"),
        Index("idx_campuses_parent_inst", "parent_institution_id"),
    )

    record_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    parent_institution_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=False)
    official_name: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_name: Mapped[str] = mapped_column(Text, nullable=False)
    campus_type: Mapped[str] = mapped_column(Text, nullable=False)
    campus_record_origin: Mapped[str] = mapped_column(Text, nullable=False)
    province_territory: Mapped[str] = mapped_column(Text, nullable=False)
    city: Mapped[str | None] = mapped_column(Text, nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    latitude: Mapped[float | None] = mapped_column(Numeric(9, 6), nullable=True)
    longitude: Mapped[float | None] = mapped_column(Numeric(9, 6), nullable=True)
    hec_recognition_status: Mapped[str] = mapped_column(Text, nullable=False)
    operational_status: Mapped[str] = mapped_column(Text, nullable=False)
    is_main_campus: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=text("false"))


class Department(Base):
    __tablename__ = "departments"
    __table_args__ = (
        UniqueConstraint("institution_id", "normalized_name", name="uq_dept_inst_norm"),
    )

    department_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    institution_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=False)
    department_name: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_name: Mapped[str] = mapped_column(Text, nullable=False)
    faculty_or_school: Mapped[str | None] = mapped_column(Text, nullable=True)


class InstitutionAffiliation(Base, PublicationWorkflowMixin, TimestampMixin):
    __tablename__ = "institution_affiliations"
    __table_args__ = (
        CheckConstraint("affiliation_type IN ('affiliated_college', 'constituent_college', 'sub_campus_college', 'recognized_center')", name="chk_affil_type"),
        CheckConstraint("verification_status IN ('official_listed', 'needs_review', 'expired')", name="chk_affil_ver"),
        *PublicationWorkflowMixin.workflow_constraints("affil"),
        Index("idx_affil_parent_inst", "affiliating_institution_id"),
    )

    affiliation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    college_name: Mapped[str] = mapped_column(Text, nullable=False)
    college_normalized_name: Mapped[str] = mapped_column(Text, nullable=False)
    college_city: Mapped[str | None] = mapped_column(Text, nullable=True)
    college_province_territory: Mapped[str | None] = mapped_column(Text, nullable=True)
    affiliating_institution_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=False)
    affiliation_type: Mapped[str] = mapped_column(Text, nullable=False)
    effective_from: Mapped[date | None] = mapped_column(Date, nullable=True)
    effective_to: Mapped[date | None] = mapped_column(Date, nullable=True)
    source_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("sources.source_id", ondelete="RESTRICT"), nullable=True)
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    verification_status: Mapped[str] = mapped_column(Text, nullable=False)
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
