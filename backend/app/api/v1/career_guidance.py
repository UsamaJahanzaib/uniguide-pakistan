"""Read-only Stage 17.4 Career Guidance endpoints mounted under /public and /preview."""

from collections.abc import Callable
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_public_db
from app.repositories.career_guidance import CareerGuidanceRepository
from app.schemas.career_guidance import (
    SUPPORTED_QUALIFICATIONS,
    SUPPORTED_SUBJECT_GROUPS,
    DegreeCategoriesResponse,
    DegreesMetadataResponse,
    ExploreResponse,
    ExploreSuggestion,
    GuidanceEvaluateResponse,
    GuidanceRecommendationResponse,
    ProfileValidationResponse,
    QualificationOption,
    QualificationsMetadataResponse,
    StudentGuidanceProfile,
    SubjectGroupOption,
)
from app.services.career_discovery import explore_suggestions

PROVINCES = [
    "Punjab",
    "Sindh",
    "Khyber_Pakhtunkhwa",
    "ICT",
    "Balochistan",
    "AJK",
    "Gilgit_Baltistan",
]
from app.services.recommendation_service import RecommendationService


def _split_list_param(values: list[str] | None) -> list[str]:
    """Accept repeated query params and comma-separated values."""
    out: list[str] = []
    for value in values or []:
        out.extend(v.strip() for v in value.split(",") if v.strip())
    return out


def build_career_guidance_router(
    *,
    get_db_dep: Callable = get_public_db,
    view_prefix: str = "published_",
) -> APIRouter:
    """Build deterministic career-guidance endpoints for published_* or preview_* views."""
    r = APIRouter(prefix="/career-guidance")
    scope = "preview" if view_prefix == "preview_" else "published"

    @r.get("/qualifications", response_model=QualificationsMetadataResponse)
    def list_qualifications():
        return QualificationsMetadataResponse(
            qualifications=[QualificationOption(**q) for q in SUPPORTED_QUALIFICATIONS],
            subject_groups=[SubjectGroupOption(**s) for s in SUPPORTED_SUBJECT_GROUPS],
            provinces=list(PROVINCES),
        )

    @r.get("/degrees", response_model=DegreesMetadataResponse)
    def list_degrees(
        q: str | None = None,
        level: str = Query("undergraduate"),
        category: str | None = None,
        limit: int = Query(50, ge=1, le=200),
        offset: int = Query(0, ge=0),
        db: Session = Depends(get_db_dep),
    ):
        items, total = CareerGuidanceRepository(db, view_prefix=view_prefix).list_degrees(
            q=q, level=level, limit=limit, offset=offset, category=category
        )
        return DegreesMetadataResponse(items=items, total=total, data_visibility_scope=scope)

    @r.get("/degrees/categories", response_model=DegreeCategoriesResponse)
    def list_degree_categories(db: Session = Depends(get_db_dep)):
        categories, total_groups = CareerGuidanceRepository(
            db, view_prefix=view_prefix
        ).list_degree_categories()
        return DegreeCategoriesResponse(
            categories=categories,
            total_groups=total_groups,
            data_visibility_scope=scope,
        )

    @r.get("/explore", response_model=ExploreResponse)
    def explore_fields(
        subjects: list[str] | None = Query(None),
        interests: list[str] | None = Query(None),
    ):
        suggestions = [
            ExploreSuggestion(**s)
            for s in explore_suggestions(
                _split_list_param(subjects), _split_list_param(interests)
            )
        ]
        return ExploreResponse(suggestions=suggestions, data_visibility_scope=scope)

    @r.post("/profile/validate", response_model=ProfileValidationResponse)
    def validate_profile(profile: StudentGuidanceProfile):
        warnings: list[str] = []
        if profile.qualification == "a_level" and profile.ibcc_equivalence_available is not True:
            warnings.append("A-Level / foreign qualifications require an official IBCC equivalence certificate.")
        if profile.result_status in ("awaiting_results", "expected_marks"):
            warnings.append("Awaiting or expected marks yield conditional eligibility until final results are declared.")
        if profile.entry_test_status == "planned":
            warnings.append("Entry test is planned but not yet taken; eligibility stays conditional until a score is provided.")
        elif not profile.entry_test_taken:
            warnings.append("Many Pakistani universities require an institutional, NTS NAT, or PEC-approved entry test.")
        return ProfileValidationResponse(
            valid=True,
            calculated_percentage=profile.calculated_percentage,
            ssc_percentage=profile.ssc_percentage,
            warnings=warnings,
        )

    @r.post("/evaluate", response_model=GuidanceEvaluateResponse)
    def evaluate_eligibility(
        profile: StudentGuidanceProfile,
        level: str | None = Query(None),
        db: Session = Depends(get_db_dep),
    ):
        repo = CareerGuidanceRepository(db, view_prefix=view_prefix)
        effective_level = level or profile.level or "all"
        candidates, rules_by_inst, truncated = repo.fetch_candidates_and_rules(
            degree_query=profile.preferred_degree_query,
            level=effective_level,
        )
        return RecommendationService().evaluate_candidates(
            profile, candidates, rules_by_inst, view_prefix=view_prefix,
            level=effective_level, candidates_truncated=truncated,
        )

    @r.post("/recommendations", response_model=GuidanceRecommendationResponse)
    def get_recommendations(
        profile: StudentGuidanceProfile,
        level: str | None = Query(None),
        db: Session = Depends(get_db_dep),
    ):
        repo = CareerGuidanceRepository(db, view_prefix=view_prefix)
        effective_level = level or profile.level or "all"
        candidates, rules_by_inst, truncated = repo.fetch_candidates_and_rules(
            degree_query=profile.preferred_degree_query,
            level=effective_level,
            alternative_degree_queries=profile.alternative_degree_queries,
        )
        fee_by_offering, fee_by_institution = {}, {}
        scholarship_counts = {}
        if candidates:
            inst_ids = list({c.institution_id for c in candidates})
            fee_by_offering, fee_by_institution = repo.fetch_fee_summaries(inst_ids)
            scholarship_counts = repo.fetch_scholarship_counts(inst_ids)
        return RecommendationService().recommend(
            profile, candidates, rules_by_inst, view_prefix=view_prefix,
            level=effective_level, candidates_truncated=truncated,
            fee_by_offering=fee_by_offering,
            fee_by_institution=fee_by_institution,
            scholarship_counts=scholarship_counts,
        )

    return r
