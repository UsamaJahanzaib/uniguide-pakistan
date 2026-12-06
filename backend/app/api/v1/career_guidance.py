"""Read-only Stage 17.4 Career Guidance endpoints mounted under /public and /preview."""

from collections.abc import Callable
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_public_db
from app.repositories.career_guidance import CareerGuidanceRepository
from app.schemas.career_guidance import (
    SUPPORTED_QUALIFICATIONS,
    SUPPORTED_SUBJECT_GROUPS,
    DegreesMetadataResponse,
    GuidanceEvaluateResponse,
    GuidanceRecommendationResponse,
    ProfileValidationResponse,
    QualificationOption,
    QualificationsMetadataResponse,
    StudentGuidanceProfile,
    SubjectGroupOption,
)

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
        limit: int = Query(50, ge=1, le=200),
        db: Session = Depends(get_db_dep),
    ):
        items, total = CareerGuidanceRepository(db, view_prefix=view_prefix).list_degrees(
            q=q, level=level, limit=limit
        )
        return DegreesMetadataResponse(items=items, total=total, data_visibility_scope=scope)

    @r.post("/profile/validate", response_model=ProfileValidationResponse)
    def validate_profile(profile: StudentGuidanceProfile):
        warnings: list[str] = []
        if profile.qualification == "a_level" and profile.ibcc_equivalence_available is not True:
            warnings.append("A-Level / foreign qualifications require an official IBCC equivalence certificate.")
        if profile.result_status in ("awaiting_results", "expected_marks"):
            warnings.append("Awaiting or expected marks yield conditional eligibility until final results are declared.")
        if not profile.entry_test_taken:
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
        db: Session = Depends(get_db_dep),
    ):
        repo = CareerGuidanceRepository(db, view_prefix=view_prefix)
        candidates, rules_by_inst = repo.fetch_candidates_and_rules(
            degree_query=profile.preferred_degree_query,
            level="undergraduate",
        )
        return RecommendationService().evaluate_candidates(
            profile, candidates, rules_by_inst, view_prefix=view_prefix
        )

    @r.post("/recommendations", response_model=GuidanceRecommendationResponse)
    def get_recommendations(
        profile: StudentGuidanceProfile,
        db: Session = Depends(get_db_dep),
    ):
        repo = CareerGuidanceRepository(db, view_prefix=view_prefix)
        candidates, rules_by_inst = repo.fetch_candidates_and_rules(
            degree_query=profile.preferred_degree_query,
            level="undergraduate",
        )
        return RecommendationService().recommend(
            profile, candidates, rules_by_inst, view_prefix=view_prefix
        )

    return r
