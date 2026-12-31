"""Pydantic v2 schemas and canonical taxonomies for the Stage 17.4 Career Guidance Engine."""

from datetime import date
from typing import Literal
import uuid
from pydantic import BaseModel, Field, model_validator

from app.schemas.common import CaveatItem, ProvenanceRef

QualificationCode = Literal[
    "fsc_pre_eng",
    "fsc_pre_med",
    "ics",
    "fa",
    "icom",
    "a_level",
    "dae",
    "hssc_other",
    "matric",
    "other",
]

SubjectGroupCode = Literal[
    "pre_engineering",
    "pre_medical",
    "ics_math_physics",
    "ics_math_stats",
    "commerce",
    "humanities",
    "a_level_stem",
    "a_level_non_stem",
    "dae_tech",
    "other",
]

ProvinceCode = Literal[
    "Punjab",
    "Sindh",
    "Khyber_Pakhtunkhwa",
    "ICT",
    "Balochistan",
    "AJK",
    "Gilgit_Baltistan",
]

RequirementStatus = Literal[
    "SATISFIED",
    "NOT_SATISFIED",
    "UNKNOWN",
    "NOT_APPLICABLE",
    "CONDITIONAL",
]

EligibilityOutcome = Literal[
    "ELIGIBLE",
    "CONDITIONALLY_ELIGIBLE",
    "INSUFFICIENT_INFORMATION",
    "INELIGIBLE",
]

SUPPORTED_QUALIFICATIONS: list[dict[str, str]] = [
    {"code": "fsc_pre_eng", "label": "FSc (Pre-Engineering)", "education_level": "HSSC (12 Years)"},
    {"code": "fsc_pre_med", "label": "FSc (Pre-Medical)", "education_level": "HSSC (12 Years)"},
    {"code": "ics", "label": "ICS (Intermediate in Computer Science)", "education_level": "HSSC (12 Years)"},
    {"code": "fa", "label": "FA (Intermediate in Arts / Humanities)", "education_level": "HSSC (12 Years)"},
    {"code": "icom", "label": "I.Com (Intermediate in Commerce)", "education_level": "HSSC (12 Years)"},
    {"code": "a_level", "label": "A-Level / Foreign Equivalent (IBCC Required)", "education_level": "12 Years Equivalent"},
    {"code": "dae", "label": "DAE (Diploma of Associate Engineer - 3 Years)", "education_level": "Technical Diploma"},
    {"code": "hssc_other", "label": "Other HSSC / 12-Year Qualification", "education_level": "HSSC (12 Years)"},
    {"code": "matric", "label": "Matric / SSC / O-Level (10 Years)", "education_level": "SSC (10 Years)"},
    {"code": "other", "label": "Other Qualification", "education_level": "Other"},
]

SUPPORTED_SUBJECT_GROUPS: list[dict[str, str]] = [
    {"code": "pre_engineering", "label": "Pre-Engineering (Physics, Chemistry, Mathematics)"},
    {"code": "pre_medical", "label": "Pre-Medical (Physics, Chemistry, Biology)"},
    {"code": "ics_math_physics", "label": "ICS (Mathematics, Physics, Computer Science)"},
    {"code": "ics_math_stats", "label": "ICS (Mathematics, Statistics, Computer Science)"},
    {"code": "commerce", "label": "Commerce (Accounting, Economics, Business Math)"},
    {"code": "humanities", "label": "Arts / Humanities / General Science"},
    {"code": "a_level_stem", "label": "A-Level STEM (with Mathematics / Physics)"},
    {"code": "a_level_non_stem", "label": "A-Level Non-STEM / Humanities / Business"},
    {"code": "dae_tech", "label": "DAE Relevant Engineering Technology"},
    {"code": "other", "label": "Other Subject Combination"},
]


class QualificationOption(BaseModel):
    code: str
    label: str
    education_level: str


class SubjectGroupOption(BaseModel):
    code: str
    label: str


class QualificationsMetadataResponse(BaseModel):
    qualifications: list[QualificationOption]
    subject_groups: list[SubjectGroupOption]
    provinces: list[str]


class DegreeOptionItem(BaseModel):
    program_title: str
    normalized_title: str
    discipline_broad: str | None = None
    level: str
    offering_count: int
    # Number of near-identical title variants grouped under this item by
    # derived canonical key (award + core discipline). 1 = no grouping.
    variant_count: int = 1


class DegreeCategoryItem(BaseModel):
    key: str
    label: str
    count: int


class DegreeCategoriesResponse(BaseModel):
    categories: list[DegreeCategoryItem]
    total_groups: int
    data_visibility_scope: Literal["published", "preview"]


class ExploreSuggestion(BaseModel):
    category_key: str
    category_label: str
    why: str
    degree_examples: list[str] = Field(default_factory=list)


class ExploreResponse(BaseModel):
    suggestions: list[ExploreSuggestion] = Field(default_factory=list)
    data_visibility_scope: Literal["published", "preview"]


class FeeSummary(BaseModel):
    """Verified current fee schedule summary. Only ever populated from
    published current_fee_schedules + fee_components; never invented.
    ``total_amount`` is the sum of all components on the schedule; when the
    schedule has no components it is None (not zero)."""

    schedule_id: uuid.UUID | None = None
    academic_session: str | None = None
    currency: str
    billing_basis: str | None = None
    total_amount: float | None = None
    tuition_amount: float | None = None
    source_url: str | None = None
    is_current: bool = True


RecommendationCategory = Literal[
    "strong_match",
    "suitable",
    "needs_more_information",
    "alternative_pathway",
    "ineligible_explained",
]

ALLOWED_DEGREE_LEVELS: frozenset[str] = frozenset({
    "all", "undergraduate", "postgraduate", "doctoral", "professional", "diploma", "certificate",
})

# Frontend study-mode values mapped onto the catalog modes
# (programs/offerings use on_campus | online | hybrid). "part_time" has no
# catalog mode, so it is accepted but stays neutral in scoring.
ALLOWED_PREFERRED_MODES: frozenset[str] = frozenset({
    "full_time", "part_time", "online", "on_campus", "hybrid",
})


class DegreesMetadataResponse(BaseModel):
    items: list[DegreeOptionItem]
    total: int
    data_visibility_scope: Literal["published", "preview"]


class StudentGuidanceProfile(BaseModel):
    """Validated student academic profile. Not persisted server-side."""

    math_percent: float | None = Field(None, ge=0, le=100)
    physics_percent: float | None = Field(None, ge=0, le=100)
    qualification: QualificationCode
    subject_group: SubjectGroupCode
    subjects: list[str] = Field(default_factory=list, max_length=15)
    obtained_marks: float = Field(..., ge=0)
    total_marks: float = Field(..., gt=0)
    ssc_obtained_marks: float | None = Field(default=None, ge=0)
    ssc_total_marks: float | None = Field(default=None, gt=0)
    result_status: Literal["completed", "awaiting_results", "expected_marks"] = "completed"
    ibcc_equivalence_available: bool | None = None
    # Optional since v2: undecided students have no preferred degree yet.
    # When absent, /evaluate returns empty evaluations with an explore hint
    # and /recommendations returns field suggestions instead of matches.
    preferred_degree_query: str | None = Field(default=None, min_length=2, max_length=120)
    # Degree level for discovery. "all" searches every level (including
    # professional degrees such as MBBS/DVM/DPT/LLB); the frontend sends the
    # selected degree's level once a degree is chosen.
    level: str = "all"
    alternative_degree_queries: list[str] = Field(default_factory=list, max_length=3)
    budget_pkr_per_semester: float | None = Field(default=None, ge=0)
    hostel_required: bool = False
    scholarship_required: bool = False
    preferred_mode: str | None = Field(default=None, max_length=20)
    preferred_cities: list[str] = Field(default_factory=list, max_length=5)
    entry_test_status: Literal["taken", "planned", "not_taken", "unknown"] | None = None
    entry_test_date: date | None = None
    completion_year: int | None = Field(default=None, ge=1990, le=2100)
    board_or_university: str | None = Field(default=None, max_length=120)
    preferred_sector: Literal["public", "private", "both"] = "both"
    preferred_province: ProvinceCode | None = None
    preferred_city: str | None = Field(default=None, max_length=80)
    willing_to_relocate: bool = False
    entry_test_taken: bool = False
    entry_test_name: str | None = Field(default=None, max_length=80)
    entry_test_score_percent: float | None = Field(default=None, ge=0, le=100)

    @model_validator(mode="after")
    def validate_marks_and_ssc(self) -> "StudentGuidanceProfile":
        if self.obtained_marks > self.total_marks:
            raise ValueError("obtained_marks cannot exceed total_marks.")
        if (self.ssc_obtained_marks is None) != (self.ssc_total_marks is None):
            raise ValueError("Both ssc_obtained_marks and ssc_total_marks must be provided together.")
        if self.ssc_obtained_marks is not None and self.ssc_total_marks is not None:
            if self.ssc_obtained_marks > self.ssc_total_marks:
                raise ValueError("ssc_obtained_marks cannot exceed ssc_total_marks.")
        self.subjects = [s.strip() for s in self.subjects if s and s.strip()]
        if self.preferred_degree_query is not None:
            self.preferred_degree_query = self.preferred_degree_query.strip() or None
            if self.preferred_degree_query is not None and len(self.preferred_degree_query) < 2:
                raise ValueError("preferred_degree_query must contain at least 2 non-whitespace characters.")
        if self.level is not None:
            self.level = self.level.strip().lower()
            if self.level not in ALLOWED_DEGREE_LEVELS:
                raise ValueError(f"level must be one of {sorted(ALLOWED_DEGREE_LEVELS)}.")
        self.alternative_degree_queries = [
            q.strip() for q in self.alternative_degree_queries if q and q.strip()
        ][:3]
        for q in self.alternative_degree_queries:
            if len(q) < 2:
                raise ValueError("Each alternative_degree_query must contain at least 2 non-whitespace characters.")
        self.preferred_cities = [c.strip() for c in self.preferred_cities if c and c.strip()][:5]
        if self.preferred_mode is not None:
            self.preferred_mode = self.preferred_mode.strip().lower()
            if self.preferred_mode not in ALLOWED_PREFERRED_MODES:
                raise ValueError(f"preferred_mode must be one of {sorted(ALLOWED_PREFERRED_MODES)}.")
        # Keep entry_test_taken in sync with entry_test_status (status wins
        # when both are given; a bare bool implies the matching status).
        if self.entry_test_status is not None:
            self.entry_test_taken = self.entry_test_status == "taken"
        elif self.entry_test_taken:
            self.entry_test_status = "taken"
        if self.preferred_city is not None:
            self.preferred_city = self.preferred_city.strip() or None
        if self.entry_test_name is not None:
            self.entry_test_name = self.entry_test_name.strip() or None
        if self.board_or_university is not None:
            self.board_or_university = self.board_or_university.strip() or None
        return self

    @property
    def calculated_percentage(self) -> float:
        return round((self.obtained_marks / self.total_marks) * 100.0, 2)

    @property
    def ssc_percentage(self) -> float | None:
        if self.ssc_obtained_marks is not None and self.ssc_total_marks:
            return round((self.ssc_obtained_marks / self.ssc_total_marks) * 100.0, 2)
        return None


class ProfileValidationResponse(BaseModel):
    valid: bool
    calculated_percentage: float
    ssc_percentage: float | None = None
    warnings: list[str] = Field(default_factory=list)


class RequirementCheckResult(BaseModel):
    dimension: Literal[
        "qualification_compatibility",
        "subject_group_compatibility",
        "required_subjects",
        "minimum_percentage",
        "ssc_requirement",
        "hssc_requirement",
        "entry_test_requirement",
        "math_deficiency_remedial",
        "offering_availability",
        "rule_verification_and_session",
    ]
    status: RequirementStatus
    detail: str
    evidence_field: str | None = None


class RuleMetadataOut(BaseModel):
    rule_id: uuid.UUID | None = None
    scope_type: str | None = None
    academic_session: str | None = None
    official_wording: str | None = None
    structured_criteria_populated: bool = False
    provenance: ProvenanceRef | None = None


class ProgramEligibilityEvaluation(BaseModel):
    institution_id: uuid.UUID
    institution_name: str
    institution_slug: str
    sector: str
    province_territory: str
    city: str | None = None
    program_id: uuid.UUID
    program_title: str
    level: str
    offering_id: uuid.UUID | None = None
    campus_id: uuid.UUID | None = None
    campus_name: str | None = None
    overall_status: EligibilityOutcome
    dimension_checks: list[RequirementCheckResult]
    satisfied_requirements: list[str] = Field(default_factory=list)
    unmet_requirements: list[str] = Field(default_factory=list)
    unknown_requirements: list[str] = Field(default_factory=list)
    conditional_requirements: list[str] = Field(default_factory=list)
    rule_metadata: RuleMetadataOut
    caveats: list[CaveatItem] = Field(default_factory=list)


class GuidanceEvaluateResponse(BaseModel):
    algorithm_version: str = "1.0.0"
    data_visibility_scope: Literal["published", "preview"]
    is_preview_data: bool
    calculated_percentage: float
    ssc_percentage: float | None = None
    evaluations: list[ProgramEligibilityEvaluation]
    total_evaluated: int
    candidates_truncated: bool = False
    explore_hint: str | None = None
    governance_notice: str


class GuidanceRecommendationItem(ProgramEligibilityEvaluation):
    ranking_score: float
    score_breakdown: dict[str, float]
    selection_reasons: list[str] = Field(default_factory=list)
    preference_matches: list[str] = Field(default_factory=list)
    preference_mismatches: list[str] = Field(default_factory=list)
    admission_status: str | None = None
    alternative_campuses: list[str] = Field(default_factory=list)
    matched_canonical_program: str | None = None
    recommendation_category: RecommendationCategory = "needs_more_information"
    # Verified current fee schedule summary for this offering/institution
    # when the data exists; None means "no verified fee data", never zero.
    fees: FeeSummary | None = None
    scholarships_available: bool = False
    scholarship_count: int = 0
    disclaimer: str = (
        "This deterministic assessment does not guarantee admission; final merit cut-offs and official university prospectuses govern admission."
    )


class ExcludedCandidateSummary(BaseModel):
    institution_id: uuid.UUID
    institution_name: str
    program_title: str
    exclusion_reason: str


class AdmissionCheck(BaseModel):
    minimum_ssc: int | None
    institution: str
    minimum_hssc: int
    failed: list[str]
    pending: list[str]
    aggregate: float | None
    formula: str
    source: str
    merit_source: str


class GuidanceRecommendationResponse(BaseModel):
    admission_checks: list[AdmissionCheck] = Field(default_factory=list)
    algorithm_version: str = "1.0.0"
    scoring_version: str = "1.0.0"
    data_visibility_scope: Literal["published", "preview"]
    is_preview_data: bool
    calculated_percentage: float
    ssc_percentage: float | None = None
    total_candidates_evaluated: int
    recommendations: list[GuidanceRecommendationItem] = Field(default_factory=list)
    excluded_candidates: list[ExcludedCandidateSummary] = Field(default_factory=list)
    # Up to 3 INELIGIBLE candidates, surfaced with their unmet requirements
    # as explained results. They are kept out of `recommendations` so the
    # INELIGIBLE hard gate before ranking is preserved.
    ineligible_explained: list[GuidanceRecommendationItem] = Field(default_factory=list)
    candidates_truncated: bool = False
    explore_suggestions: list[ExploreSuggestion] = Field(default_factory=list)
    insufficient_data_notice: str | None = None
    governance_notice: str
