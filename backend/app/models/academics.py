"""Academic models: disciplines, programs, offerings, eligibility, admissions, fees, scholarships."""

from datetime import date, datetime
import uuid

from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, ForeignKey, Index, Numeric, SmallInteger, Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, PublicationWorkflowMixin, TimestampMixin


class Discipline(Base):
    __tablename__ = "disciplines"

    discipline_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    broad_name: Mapped[str] = mapped_column(Text, nullable=False)
    specific_name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)


class Program(Base, PublicationWorkflowMixin, TimestampMixin):
    __tablename__ = "programs"
    __table_args__ = (
        CheckConstraint("level IN ('undergraduate', 'postgraduate', 'doctoral', 'professional', 'diploma', 'certificate')", name="chk_prog_level"),
        CheckConstraint("mode IN ('on_campus', 'online', 'hybrid')", name="chk_prog_mode"),
        *PublicationWorkflowMixin.workflow_constraints("prog"),
        Index(
            "uq_programs_canonical",
            "institution_id",
            "normalized_title",
            "level",
            text("COALESCE(department_key, '')"),
            text("COALESCE(discipline_specific, '')"),
            unique=True,
        ),
        Index("idx_prog_title_trgm", "official_title", postgresql_using="gin", postgresql_ops={"official_title": "gin_trgm_ops"}),
    )

    program_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    institution_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=False)
    department_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("departments.department_id", ondelete="RESTRICT"), nullable=True)
    discipline_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("disciplines.discipline_id", ondelete="RESTRICT"), nullable=True)
    department_key: Mapped[str | None] = mapped_column(Text, nullable=True)
    official_title: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_title: Mapped[str] = mapped_column(Text, nullable=False)
    award_title: Mapped[str | None] = mapped_column(Text, nullable=True)
    discipline_broad: Mapped[str | None] = mapped_column(Text, nullable=True)
    discipline_specific: Mapped[str | None] = mapped_column(Text, nullable=True)
    level: Mapped[str] = mapped_column(Text, nullable=False)
    mode: Mapped[str] = mapped_column(Text, nullable=False)
    duration_years: Mapped[float | None] = mapped_column(Numeric(4, 2), nullable=True)
    credit_hours: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)
    official_program_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    verification_status: Mapped[str] = mapped_column(Text, nullable=False)
    retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ProgramOffering(Base, PublicationWorkflowMixin, TimestampMixin):
    __tablename__ = "program_offerings"
    __table_args__ = (
        CheckConstraint("campus_resolution_status IN ('verified_main_campus', 'verified_stage1_sub_campus', 'verified_city_site_of_main', 'virtual_online', 'unresolved_campus')", name="chk_off_campus_res"),
        CheckConstraint("mode IN ('on_campus', 'online', 'hybrid')", name="chk_off_mode"),
        *PublicationWorkflowMixin.workflow_constraints("off"),
        Index("idx_offerings_program_campus", "program_id", "campus_id"),
    )

    offering_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    program_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("programs.program_id", ondelete="RESTRICT"), nullable=False)
    campus_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("campuses.record_id", ondelete="RESTRICT"), nullable=True)
    institution_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=False)
    raw_campus_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    campus_resolution_status: Mapped[str] = mapped_column(Text, nullable=False)
    mode: Mapped[str] = mapped_column(Text, nullable=False)
    study_shift: Mapped[str | None] = mapped_column(Text, nullable=True)
    catalog_status: Mapped[str | None] = mapped_column(Text, nullable=True)
    official_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    verification_status: Mapped[str] = mapped_column(Text, nullable=False)
    retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class EligibilityRule(Base, PublicationWorkflowMixin, TimestampMixin):
    __tablename__ = "eligibility_rules"
    __table_args__ = (
        CheckConstraint("scope_type IN ('offering_specific', 'institution_or_level_wide')", name="chk_elig_scope"),
        CheckConstraint("minimum_marks_percent IS NULL OR (minimum_marks_percent >= 0 AND minimum_marks_percent <= 100)", name="chk_elig_pct"),
        *PublicationWorkflowMixin.workflow_constraints("elig"),
        Index("idx_elig_structured_gin", "structured_criteria", postgresql_using="gin"),
    )

    rule_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    institution_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=False)
    offering_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("program_offerings.offering_id", ondelete="RESTRICT"), nullable=True)
    scope_type: Mapped[str] = mapped_column(Text, nullable=False)
    academic_session: Mapped[str | None] = mapped_column(Text, nullable=True)
    applicant_qualification: Mapped[str | None] = mapped_column(Text, nullable=True)
    minimum_marks_percent: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    minimum_grade: Mapped[str | None] = mapped_column(Text, nullable=True)
    entry_test_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    entry_test_minimum: Mapped[float | None] = mapped_column(Numeric(6, 2), nullable=True)
    entry_test_weight_percent: Mapped[float | None] = mapped_column(Numeric(5, 2), nullable=True)
    official_wording: Mapped[str | None] = mapped_column(Text, nullable=True)
    structured_criteria: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    verification_status: Mapped[str] = mapped_column(Text, nullable=False)
    retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AdmissionCycle(Base, PublicationWorkflowMixin, TimestampMixin):
    __tablename__ = "admission_cycles"
    __table_args__ = (
        CheckConstraint("admission_status IN ('open', 'announced', 'closed', 'not_announced')", name="chk_adm_status"),
        *PublicationWorkflowMixin.workflow_constraints("adm"),
        Index("idx_adm_inst_deadline", "institution_id", "application_deadline_date"),
    )

    cycle_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    institution_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=False)
    offering_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("program_offerings.offering_id", ondelete="RESTRICT"), nullable=True)
    academic_session: Mapped[str | None] = mapped_column(Text, nullable=True)
    cycle_name: Mapped[str] = mapped_column(Text, nullable=False)
    intake_name: Mapped[str | None] = mapped_column(Text, nullable=True)
    application_open_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    application_deadline_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    test_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    admission_status: Mapped[str] = mapped_column(Text, nullable=False)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class FeeSchedule(Base, PublicationWorkflowMixin, TimestampMixin):
    __tablename__ = "fee_schedules"
    __table_args__ = (
        CheckConstraint("currency IN ('PKR', 'USD')", name="chk_fee_currency"),
        *PublicationWorkflowMixin.workflow_constraints("fee"),
        Index("idx_fee_inst_year", "institution_id", "session_end_year"),
    )

    schedule_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    institution_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=False)
    offering_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("program_offerings.offering_id", ondelete="RESTRICT"), nullable=True)
    academic_session: Mapped[str | None] = mapped_column(Text, nullable=True)
    session_start_year: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    session_end_year: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    is_session_dated: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=text("false"))
    applicant_category: Mapped[str | None] = mapped_column(Text, nullable=True)
    currency: Mapped[str] = mapped_column(Text, nullable=False)
    billing_basis: Mapped[str] = mapped_column(Text, nullable=False)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    verification_status: Mapped[str] = mapped_column(Text, nullable=False)
    retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class FeeComponent(Base):
    __tablename__ = "fee_components"
    __table_args__ = (
        CheckConstraint("amount >= 0", name="chk_fee_comp_amount"),
        CheckConstraint("currency IN ('PKR', 'USD')", name="chk_fee_comp_currency"),
    )

    component_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    schedule_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("fee_schedules.schedule_id", ondelete="CASCADE"), nullable=False)
    component_type: Mapped[str] = mapped_column(Text, nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(Text, nullable=False)
    is_refundable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, server_default=text("false"))


class Scholarship(Base, PublicationWorkflowMixin, TimestampMixin):
    __tablename__ = "scholarships"
    __table_args__ = (
        *PublicationWorkflowMixin.workflow_constraints("sch"),
    )

    scholarship_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    institution_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("institutions.record_id", ondelete="RESTRICT"), nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    scholarship_type: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    coverage_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    academic_session: Mapped[str | None] = mapped_column(Text, nullable=True)
    application_deadline_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_ongoing: Mapped[bool | None] = mapped_column(Boolean, nullable=True, default=None)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    retrieved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
