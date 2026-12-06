"""Pydantic v2 response schemas for all public student-facing read endpoints."""

from datetime import date, datetime
from typing import Generic, Literal, TypeVar
import uuid
from pydantic import BaseModel, Field

from app.schemas.common import CaveatItem, ProvenanceRef

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class PublicUniversitySummary(BaseModel):
    institution_id: uuid.UUID
    canonical_name: str
    official_name_as_published: str
    short_name: str | None = None
    slug: str
    sector: str
    institution_type: str
    has_classification_caveat: bool
    province_territory: str
    city: str | None = None
    official_website_url: str | None = None
    provenance: ProvenanceRef
    caveats: list[CaveatItem] = Field(default_factory=list)


class PublicCampusOut(BaseModel):
    campus_id: uuid.UUID
    institution_id: uuid.UUID
    official_name: str
    normalized_name: str
    campus_type: str
    campus_record_origin: str
    province_territory: str
    city: str | None = None
    hec_recognition_status: str
    operational_status: str
    is_main_campus: bool
    publication_campus_label: str
    caveats: list[CaveatItem] = Field(default_factory=list)


class PublicUniversityDetail(PublicUniversitySummary):
    chartered_by: str | None = None
    operational_status: str
    verification_status: str
    campuses: list[PublicCampusOut] = Field(default_factory=list)
    program_counts_by_level: dict[str, int] = Field(default_factory=dict)


class PublicOfferingOut(BaseModel):
    offering_id: uuid.UUID
    program_id: uuid.UUID
    campus_id: uuid.UUID | None = None
    institution_id: uuid.UUID
    raw_campus_name: str | None = None
    campus_resolution_status: str
    is_campus_unresolved: bool
    mode: str
    study_shift: str | None = None
    provenance: ProvenanceRef
    caveats: list[CaveatItem] = Field(default_factory=list)


class PublicAccreditationOut(BaseModel):
    accreditation_id: uuid.UUID
    authority_acronym: str
    institution_id: uuid.UUID | None = None
    campus_id: uuid.UUID | None = None
    program_title: str | None = None
    qualification_level: str | None = None
    status_normalized: str
    status_as_published: str | None = None
    publication_accreditation_tier: str
    valid_from_date: date | None = None
    valid_to_date: date | None = None
    validity_precision: str
    batch_from: str | None = None
    batch_to: str | None = None
    session_start: str | None = None
    session_end: str | None = None
    provenance: ProvenanceRef
    caveats: list[CaveatItem] = Field(default_factory=list)


class PublicProgramSummary(BaseModel):
    program_id: uuid.UUID
    institution_id: uuid.UUID
    official_title: str
    normalized_title: str
    award_title: str | None = None
    discipline_broad: str | None = None
    discipline_specific: str | None = None
    level: str
    mode: str
    duration_years: float | None = None
    credit_hours: float | None = None
    provenance: ProvenanceRef
    caveats: list[CaveatItem] = Field(default_factory=list)


class PublicProgramDetail(PublicProgramSummary):
    offerings: list[PublicOfferingOut] = Field(default_factory=list)
    accreditations: list[PublicAccreditationOut] = Field(default_factory=list)


class PublicEligibilityRuleOut(BaseModel):
    rule_id: uuid.UUID
    institution_id: uuid.UUID
    offering_id: uuid.UUID | None = None
    scope_type: str
    academic_session: str | None = None
    applicant_qualification: str | None = None
    minimum_marks_percent: float | None = None
    minimum_grade: str | None = None
    entry_test_name: str | None = None
    entry_test_minimum: float | None = None
    entry_test_weight_percent: float | None = None
    official_wording: str | None = None
    structured_criteria: dict | None = None
    provenance: ProvenanceRef


class PublicEligibilityResponse(BaseModel):
    program_id: uuid.UUID
    eligibility_status: Literal["verified", "unverified"]
    rules: list[PublicEligibilityRuleOut] = Field(default_factory=list)
    caveats: list[CaveatItem] = Field(default_factory=list)


class PublicAdmissionOut(BaseModel):
    cycle_id: uuid.UUID
    institution_id: uuid.UUID
    offering_id: uuid.UUID | None = None
    academic_session: str | None = None
    cycle_name: str
    application_open_date: date | None = None
    application_deadline_date: date | None = None
    test_date: date | None = None
    source_admission_status: str
    effective_admission_state: str
    is_current: bool
    provenance: ProvenanceRef
    caveats: list[CaveatItem] = Field(default_factory=list)


class PublicFeeComponentOut(BaseModel):
    component_id: uuid.UUID
    component_type: str
    amount: float
    currency: str
    is_refundable: bool


class PublicFeeScheduleOut(BaseModel):
    schedule_id: uuid.UUID
    institution_id: uuid.UUID
    offering_id: uuid.UUID | None = None
    academic_session: str | None = None
    session_start_year: int | None = None
    session_end_year: int | None = None
    applicant_category: str | None = None
    currency: str
    billing_basis: str
    is_current: bool
    fee_freshness_label: str
    components: list[PublicFeeComponentOut] = Field(default_factory=list)
    provenance: ProvenanceRef
    caveats: list[CaveatItem] = Field(default_factory=list)


class PublicScholarshipOut(BaseModel):
    scholarship_id: uuid.UUID
    institution_id: uuid.UUID
    name: str
    scholarship_type: str
    description: str | None = None
    coverage_description: str | None = None
    is_ongoing: bool | None = None
    availability_status: Literal["ongoing", "closed_or_one_time", "unknown"] = "unknown"
    requires_portal_deadline_verification: bool
    provenance: ProvenanceRef
    caveats: list[CaveatItem] = Field(default_factory=list)


class CompareRequest(BaseModel):
    institution_ids: list[uuid.UUID] = Field(default_factory=list, max_length=4)
    program_ids: list[uuid.UUID] = Field(default_factory=list, max_length=4)


class ComparedInstitutionItem(BaseModel):
    institution: PublicUniversityDetail
    current_open_admissions_count: int
    current_fee_schedules_count: int
    caveats: list[CaveatItem] = Field(default_factory=list)


class ComparedProgramItem(BaseModel):
    program: PublicProgramDetail
    caveats: list[CaveatItem] = Field(default_factory=list)


class CompareResponse(BaseModel):
    institutions: list[ComparedInstitutionItem] = Field(default_factory=list)
    programs: list[ComparedProgramItem] = Field(default_factory=list)
