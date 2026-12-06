"""Deterministic, explainable RecommendationService for Stage 17.4.3 Career Guidance."""

import uuid

from app.schemas.career_guidance import (
    ExcludedCandidateSummary,
    GuidanceEvaluateResponse,
    GuidanceRecommendationItem,
    GuidanceRecommendationResponse,
    ProgramEligibilityEvaluation,
    StudentGuidanceProfile,
)
from app.services.eligibility_evaluator import (
    CandidateRecord,
    EligibilityEvaluator,
    EligibilityRuleRecord,
)
from app.services.program_matcher import ProgramMatchResult, match_program_title

SCORING_VERSION = "1.0.0"
ALGORITHM_VERSION = "1.1.0"

WEIGHTS: dict[str, float] = {
    "eligibility_tier": 0.35,
    "program_match": 0.25,
    "location_match": 0.20,
    "sector_match": 0.10,
    "admission_freshness": 0.10,
}

TIER_RANK: dict[str, int] = {
    "ELIGIBLE": 3,
    "CONDITIONALLY_ELIGIBLE": 2,
    "INSUFFICIENT_INFORMATION": 1,
    "INELIGIBLE": 0,
}


def _governance_notice(view_prefix: str) -> str:
    if view_prefix == "preview_":
        return (
            "DEVELOPMENT PREVIEW DATA: Evaluating against isolated preview_* views containing draft records. "
            "Unapproved Stage 17.3.1 corrections are NOT applied."
        )
    return (
        "Evaluated strictly against published_* university records. "
        "Unverified or unpopulated rules remain UNKNOWN and never guarantee admission."
    )


class RecommendationService:
    """Enforces canonical program matching, strict campus geography, and eligibility before ranking."""

    def __init__(self, evaluator: EligibilityEvaluator | None = None):
        self.evaluator = evaluator or EligibilityEvaluator()

    def evaluate_candidates(
        self,
        profile: StudentGuidanceProfile,
        candidates: list[CandidateRecord],
        rules_by_inst: dict[uuid.UUID, list[EligibilityRuleRecord]],
        *,
        view_prefix: str = "published_",
    ) -> GuidanceEvaluateResponse:
        matched_candidates = [
            cand
            for cand in candidates
            if match_program_title(
                query=profile.preferred_degree_query,
                program_title=cand.program_title,
                program_level=cand.level,
            ).matched
        ]
        evaluations = [
            self.evaluator.evaluate(profile, cand, rules_by_inst.get(cand.institution_id, []))
            for cand in matched_candidates
        ]
        scope = "preview" if view_prefix == "preview_" else "published"
        return GuidanceEvaluateResponse(
            algorithm_version=ALGORITHM_VERSION,
            data_visibility_scope=scope,
            is_preview_data=(scope == "preview"),
            calculated_percentage=profile.calculated_percentage,
            ssc_percentage=profile.ssc_percentage,
            evaluations=evaluations,
            total_evaluated=len(evaluations),
            governance_notice=_governance_notice(view_prefix),
        )

    def recommend(
        self,
        profile: StudentGuidanceProfile,
        candidates: list[CandidateRecord],
        rules_by_inst: dict[uuid.UUID, list[EligibilityRuleRecord]],
        *,
        view_prefix: str = "published_",
        max_results: int = 3,
    ) -> GuidanceRecommendationResponse:
        scope = "preview" if view_prefix == "preview_" else "published"
        excluded_by_inst: dict[uuid.UUID, ExcludedCandidateSummary] = {}
        scored_by_inst: dict[uuid.UUID, list[tuple[GuidanceRecommendationItem, int, bool]]] = {}

        for cand in candidates:
            # 1. Exact / canonical degree & level matching
            prog_match = match_program_title(
                query=profile.preferred_degree_query,
                program_title=cand.program_title,
                program_level=cand.level,
            )
            if not prog_match.matched:
                excluded_by_inst.setdefault(
                    cand.institution_id,
                    ExcludedCandidateSummary(
                        institution_id=cand.institution_id,
                        institution_name=cand.institution_name,
                        program_title=cand.program_title,
                        exclusion_reason=prog_match.reason,
                    ),
                )
                continue

            # 2. Strict campus-level geographic hard filters (never use HQ location, never fuzzy match)
            campus_prov = (cand.province_territory or "").strip() or None
            campus_city = (cand.city or "").strip() or None

            if profile.preferred_province is not None and not profile.willing_to_relocate:
                if campus_prov is None:
                    excluded_by_inst.setdefault(
                        cand.institution_id,
                        ExcludedCandidateSummary(
                            institution_id=cand.institution_id,
                            institution_name=cand.institution_name,
                            program_title=cand.program_title,
                            exclusion_reason=(
                                f"Campus province is missing/unresolved; cannot verify match for '{profile.preferred_province}'."
                            ),
                        ),
                    )
                    continue
                if campus_prov != profile.preferred_province:
                    excluded_by_inst.setdefault(
                        cand.institution_id,
                        ExcludedCandidateSummary(
                            institution_id=cand.institution_id,
                            institution_name=cand.institution_name,
                            program_title=cand.program_title,
                            exclusion_reason=(
                                f"Campus province '{campus_prov}' does not match '{profile.preferred_province}' "
                                "and willing_to_relocate is false."
                            ),
                        ),
                    )
                    continue

            if profile.preferred_city is not None and not profile.willing_to_relocate:
                if campus_city is None:
                    excluded_by_inst.setdefault(
                        cand.institution_id,
                        ExcludedCandidateSummary(
                            institution_id=cand.institution_id,
                            institution_name=cand.institution_name,
                            program_title=cand.program_title,
                            exclusion_reason=(
                                f"Campus city is missing/unresolved; cannot verify match for '{profile.preferred_city}'."
                            ),
                        ),
                    )
                    continue
                if campus_city.lower() != profile.preferred_city.strip().lower():
                    excluded_by_inst.setdefault(
                        cand.institution_id,
                        ExcludedCandidateSummary(
                            institution_id=cand.institution_id,
                            institution_name=cand.institution_name,
                            program_title=cand.program_title,
                            exclusion_reason=(
                                f"Campus city '{campus_city}' does not match requested city '{profile.preferred_city}'."
                            ),
                        ),
                    )
                    continue

            # 3. Sector preference hard filter
            if profile.preferred_sector != "both" and cand.sector.lower() != profile.preferred_sector.lower():
                excluded_by_inst.setdefault(
                    cand.institution_id,
                    ExcludedCandidateSummary(
                        institution_id=cand.institution_id,
                        institution_name=cand.institution_name,
                        program_title=cand.program_title,
                        exclusion_reason=f"Sector '{cand.sector}' does not match preferred sector '{profile.preferred_sector}'.",
                    ),
                )
                continue

            # 4. Active campus-level offering verification when geographic constraint is active
            if (profile.preferred_province or profile.preferred_city) and not profile.willing_to_relocate:
                if cand.offering_id is None or cand.campus_id is None or cand.is_campus_unresolved:
                    excluded_by_inst.setdefault(
                        cand.institution_id,
                        ExcludedCandidateSummary(
                            institution_id=cand.institution_id,
                            institution_name=cand.institution_name,
                            program_title=cand.program_title,
                            exclusion_reason="Program has no verified campus offering for the requested location.",
                        ),
                    )
                    continue

            # 5. Hard Eligibility Gate BEFORE ranking
            evaluation = self.evaluator.evaluate(profile, cand, rules_by_inst.get(cand.institution_id, []))
            if evaluation.overall_status == "INELIGIBLE":
                reason = "; ".join(evaluation.unmet_requirements) or "Minimum eligibility requirements not satisfied."
                excluded_by_inst.setdefault(
                    cand.institution_id,
                    ExcludedCandidateSummary(
                        institution_id=cand.institution_id,
                        institution_name=cand.institution_name,
                        program_title=cand.program_title,
                        exclusion_reason=f"INELIGIBLE: {reason}",
                    ),
                )
                continue

            # 6. Deterministic weighted scoring (only valid remaining candidates)
            item = self._score_candidate(profile, cand, evaluation, prog_match)
            tier_val = TIER_RANK.get(evaluation.overall_status, 0)
            campus_resolved = not cand.is_campus_unresolved and cand.campus_id is not None
            scored_by_inst.setdefault(cand.institution_id, []).append((item, tier_val, campus_resolved))

        # 7. Deduplicate per institution (pick best matching campus/offering, preserve alternative qualifying campuses)
        best_per_inst: list[tuple[GuidanceRecommendationItem, int, bool]] = []
        for inst_id, entries in scored_by_inst.items():
            excluded_by_inst.pop(inst_id, None)
            entries.sort(
                key=lambda x: (
                    -x[0].ranking_score,
                    -x[1],
                    not x[2],
                    x[0].campus_name or "",
                )
            )
            best_item, best_tier, best_resolved = entries[0]
            alt_campuses = sorted(
                {
                    e[0].campus_name
                    for e in entries[1:]
                    if e[0].campus_name and e[0].campus_name != best_item.campus_name
                }
            )
            best_item.alternative_campuses = alt_campuses
            best_per_inst.append((best_item, best_tier, best_resolved))

        # 8. Final deterministic sort across distinct universities (ceiling max_results = 3, never pad)
        best_per_inst.sort(
            key=lambda x: (
                -x[0].ranking_score,
                -x[1],
                not x[2],
                x[0].institution_name.lower(),
            )
        )
        top_items = [x[0] for x in best_per_inst[:max_results]]

        insufficient_notice = None
        if not top_items:
            insufficient_notice = (
                "No matching universities met your exact degree, campus location, and eligibility filters in the current dataset."
            )
        elif len(top_items) < max_results:
            insufficient_notice = (
                f"Only {len(top_items)} distinct university match(es) met your exact criteria; "
                "fewer than 3 results are returned rather than padding with unrelated degrees or locations."
            )
        elif all(it.overall_status == "INSUFFICIENT_INFORMATION" for it in top_items):
            insufficient_notice = (
                "Matching institutions lack populated structured_criteria in the database; "
                "requirements remain unverified and must be confirmed via official prospectuses."
            )

        return GuidanceRecommendationResponse(
            algorithm_version=ALGORITHM_VERSION,
            scoring_version=SCORING_VERSION,
            data_visibility_scope=scope,
            is_preview_data=(scope == "preview"),
            calculated_percentage=profile.calculated_percentage,
            ssc_percentage=profile.ssc_percentage,
            total_candidates_evaluated=len(candidates),
            recommendations=top_items,
            excluded_candidates=list(excluded_by_inst.values()),
            insufficient_data_notice=insufficient_notice,
            governance_notice=_governance_notice(view_prefix),
        )

    def _score_candidate(
        self,
        profile: StudentGuidanceProfile,
        cand: CandidateRecord,
        ev: ProgramEligibilityEvaluation,
        prog_match: ProgramMatchResult,
    ) -> GuidanceRecommendationItem:
        tier_raw = {
            "ELIGIBLE": 1.0,
            "CONDITIONALLY_ELIGIBLE": 0.75,
            "INSUFFICIENT_INFORMATION": 0.30,
        }.get(ev.overall_status, 0.0)

        prog_raw = {
            "canonical_exact": 1.0,
            "canonical_alias": 0.90,
            "core_phrase_exact": 0.85,
        }.get(prog_match.match_type, 0.0)

        pref_matches: list[str] = []
        pref_mismatches: list[str] = []
        campus_city = (cand.city or "").strip() or None
        campus_prov = (cand.province_territory or "").strip() or None

        if profile.preferred_city and campus_city and profile.preferred_city.strip().lower() == campus_city.lower():
            loc_raw = 1.0
            pref_matches.append(f"Campus city matches '{campus_city}'.")
        elif profile.preferred_province and campus_prov == profile.preferred_province:
            loc_raw = 0.70
            pref_matches.append(f"Campus province matches '{campus_prov}'.")
            if profile.preferred_city:
                pref_mismatches.append(f"Campus city is '{campus_city or 'unspecified'}' rather than '{profile.preferred_city}'.")
        elif profile.preferred_province is None and profile.preferred_city is None:
            loc_raw = 0.70
        elif profile.willing_to_relocate:
            loc_raw = 0.40
            pref_mismatches.append(f"Campus in '{campus_prov or 'unspecified'}' (relocation enabled).")
        else:
            loc_raw = 0.0

        if profile.preferred_sector == "both":
            sec_raw = 1.0
            pref_matches.append(f"Sector '{cand.sector}' accepted (both selected).")
        elif cand.sector.lower() == profile.preferred_sector.lower():
            sec_raw = 1.0
            pref_matches.append(f"Sector matches '{cand.sector}'.")
        else:
            sec_raw = 0.0
            pref_mismatches.append(f"Sector '{cand.sector}' differs from '{profile.preferred_sector}'.")

        adm = (cand.admission_status or "").lower()
        if adm in ("open", "currently_open"):
            adm_raw = 1.0
        elif adm in ("upcoming", "not_announced"):
            adm_raw = 0.70
        else:
            adm_raw = 0.25

        breakdown = {
            "eligibility_tier": round(tier_raw * WEIGHTS["eligibility_tier"], 4),
            "program_match": round(prog_raw * WEIGHTS["program_match"], 4),
            "location_match": round(loc_raw * WEIGHTS["location_match"], 4),
            "sector_match": round(sec_raw * WEIGHTS["sector_match"], 4),
            "admission_freshness": round(adm_raw * WEIGHTS["admission_freshness"], 4),
        }
        total_score = round(sum(breakdown.values()), 4)

        selection_reasons = [
            prog_match.reason,
            f"Eligibility status: {ev.overall_status}.",
        ]
        if ev.unknown_requirements:
            selection_reasons.append(
                f"{len(ev.unknown_requirements)} requirement dimension(s) are UNKNOWN and require manual prospectus verification."
            )

        return GuidanceRecommendationItem(
            **ev.model_dump(),
            ranking_score=total_score,
            score_breakdown=breakdown,
            selection_reasons=selection_reasons,
            preference_matches=pref_matches,
            preference_mismatches=pref_mismatches,
            admission_status=cand.admission_status,
            matched_canonical_program=prog_match.canonical_title,
        )
