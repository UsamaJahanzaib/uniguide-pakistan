"""Deterministic, explainable RecommendationService for Stage 17.4.3 Career Guidance.

v2 notes
--------
- Results are grouped into categories (max 3 per category, never padded):
  ELIGIBLE -> strong_match, CONDITIONALLY_ELIGIBLE -> suitable,
  INSUFFICIENT_INFORMATION -> needs_more_information, matches against an
  alternative degree query -> alternative_pathway. INELIGIBLE stays a hard
  gate before ranking; up to 3 ineligible candidates are surfaced separately
  in ``ineligible_explained`` (with their unmet requirements), not mixed
  into ``recommendations``.
- Soft scoring bonuses (additive, small, documented here; the 5 core weights
  and their relative order are unchanged):
  * fee_affordability +0.02 — only when a budget was given AND a
    verified current per-semester PKR fee fits the budget for this offering. Over-budget offerings are excluded.
    Missing fee data is neutral, never a penalty. Never invents fees.
  * scholarship_availability +0.02 — only when scholarship_required is true
    and published scholarships exist for the institution.
  * study_mode_match +0.02 — only when the student's preferred mode matches
    the offering/program mode where populated ("full_time" maps to the
    catalog mode "on_campus"; "part_time" has no catalog mode and is neutral).
  Total score is clamped to [0, 1]. Hostel requirement has no data source in
  the catalog, so it is accepted on the profile but cannot affect scoring.
"""

import uuid

from app.services.bscs import compare
from app.schemas.career_guidance import (
    ExcludedCandidateSummary,
    FeeSummary,
    GuidanceEvaluateResponse,
    GuidanceRecommendationItem,
    GuidanceRecommendationResponse,
    ProgramEligibilityEvaluation,
    RecommendationCategory,
    StudentGuidanceProfile,
)
from app.services.career_discovery import explore_suggestions
from app.services.eligibility_evaluator import (
    CandidateRecord,
    EligibilityEvaluator,
    EligibilityRuleRecord,
)
from app.services.program_matcher import ProgramMatchResult, match_program_title

SCORING_VERSION = "1.2.0"
ALGORITHM_VERSION = "1.4.0"

WEIGHTS: dict[str, float] = {
    "eligibility_tier": 0.35,
    "program_match": 0.25,
    "location_match": 0.20,
    "sector_match": 0.10,
    "admission_freshness": 0.10,
}

# Soft additive bonuses (see module docstring). Small by design: they can
# break ties and nudge ordering, never override eligibility or program fit.
FEE_AFFORDABILITY_BONUS = 0.02
SCHOLARSHIP_BONUS = 0.02
STUDY_MODE_BONUS = 0.02

TIER_RANK: dict[str, int] = {
    "ELIGIBLE": 3,
    "CONDITIONALLY_ELIGIBLE": 2,
    "INSUFFICIENT_INFORMATION": 1,
    "INELIGIBLE": 0,
}

CATEGORY_FOR_STATUS: dict[str, RecommendationCategory] = {
    "ELIGIBLE": "strong_match",
    "CONDITIONALLY_ELIGIBLE": "suitable",
    "INSUFFICIENT_INFORMATION": "needs_more_information",
}

# Category order in the returned list; each capped at max_results (3).
CATEGORY_ORDER: tuple[RecommendationCategory, ...] = (
    "strong_match",
    "suitable",
    "needs_more_information",
    "alternative_pathway",
)

MAX_PER_CATEGORY = 3
MAX_INELIGIBLE_EXPLAINED = 3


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


def _effective_level(profile: StudentGuidanceProfile, level: str | None) -> str:
    return (level or getattr(profile, "level", None) or "all").strip().lower()


def _normalised_mode(preferred_mode: str | None) -> str | None:
    if not preferred_mode:
        return None
    mode = preferred_mode.strip().lower()
    if mode == "full_time":
        return "on_campus"
    if mode in ("on_campus", "online", "hybrid"):
        return mode
    return None  # "part_time" has no catalog mode; stays neutral.


def _semester_fee(fee: FeeSummary | None) -> float | None:
    if not fee or not fee.is_current or fee.currency != "PKR":
        return None
    basis = (fee.billing_basis or "").strip().lower().replace(" ", "_")
    return fee.total_amount if basis in {"semester", "per_semester", "semester_wise"} else None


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
        level: str | None = None,
        candidates_truncated: bool = False,
    ) -> GuidanceEvaluateResponse:
        scope = "preview" if view_prefix == "preview_" else "published"
        if profile.preferred_degree_query is None:
            return GuidanceEvaluateResponse(
                algorithm_version=ALGORITHM_VERSION,
                data_visibility_scope=scope,
                is_preview_data=(scope == "preview"),
                calculated_percentage=profile.calculated_percentage,
                ssc_percentage=profile.ssc_percentage,
                evaluations=[],
                total_evaluated=0,
                candidates_truncated=candidates_truncated,
                explore_hint=(
                    "No degree was selected, so nothing was evaluated. "
                    "Explore fields of study first, then pick a degree to evaluate."
                ),
                governance_notice=_governance_notice(view_prefix),
            )
        effective_level = _effective_level(profile, level)
        matched_candidates = [
            cand
            for cand in candidates
            if match_program_title(
                query=cand.source_query or profile.preferred_degree_query,
                program_title=cand.program_title,
                program_level=cand.level,
                expected_level=effective_level,
            ).matched
        ]
        evaluations = [
            self.evaluator.evaluate(profile, cand, rules_by_inst.get(cand.institution_id, []))
            for cand in matched_candidates
        ]
        return GuidanceEvaluateResponse(
            algorithm_version=ALGORITHM_VERSION,
            data_visibility_scope=scope,
            is_preview_data=(scope == "preview"),
            calculated_percentage=profile.calculated_percentage,
            ssc_percentage=profile.ssc_percentage,
            evaluations=evaluations,
            total_evaluated=len(evaluations),
            candidates_truncated=candidates_truncated,
            governance_notice=_governance_notice(view_prefix),
        )

    def recommend(
        self,
        profile: StudentGuidanceProfile,
        candidates: list[CandidateRecord],
        rules_by_inst: dict[uuid.UUID, list[EligibilityRuleRecord]],
        *,
        view_prefix: str = "published_",
        max_results: int = MAX_PER_CATEGORY,
        level: str | None = None,
        candidates_truncated: bool = False,
        fee_by_offering: dict[uuid.UUID, FeeSummary] | None = None,
        fee_by_institution: dict[uuid.UUID, FeeSummary] | None = None,
        scholarship_counts: dict[uuid.UUID, int] | None = None,
    ) -> GuidanceRecommendationResponse:
        scope = "preview" if view_prefix == "preview_" else "published"

        def _empty_response(
            *,
            explore: bool = False,
            notice: str | None = None,
        ) -> GuidanceRecommendationResponse:
            return GuidanceRecommendationResponse(
                admission_checks=compare(profile),
                algorithm_version=ALGORITHM_VERSION,
                scoring_version=SCORING_VERSION,
                data_visibility_scope=scope,
                is_preview_data=(scope == "preview"),
                calculated_percentage=profile.calculated_percentage,
                ssc_percentage=profile.ssc_percentage,
                total_candidates_evaluated=len(candidates),
                recommendations=[],
                excluded_candidates=[],
                ineligible_explained=[],
                candidates_truncated=candidates_truncated,
                explore_suggestions=(
                    [s for s in explore_suggestions(profile.subjects, [])]
                    if explore
                    else []
                ),
                insufficient_data_notice=notice,
                governance_notice=_governance_notice(view_prefix),
            )

        if profile.preferred_degree_query is None:
            return _empty_response(
                explore=True,
                notice=(
                    "No degree was selected, so no recommendations were generated. "
                    "See the suggested fields of study instead."
                ),
            )

        effective_level = _effective_level(profile, level)
        fee_by_offering = fee_by_offering or {}
        fee_by_institution = fee_by_institution or {}
        scholarship_counts = scholarship_counts or {}
        excluded_by_inst: dict[uuid.UUID, ExcludedCandidateSummary] = {}
        # (institution_id, is_alternative) -> scored entries, so an institution
        # can contribute one best primary match and one best alternative match.
        scored_by_key: dict[tuple[uuid.UUID, bool], list[tuple[GuidanceRecommendationItem, int, bool]]] = {}
        ineligible_by_inst: dict[uuid.UUID, GuidanceRecommendationItem] = {}

        for cand in candidates:
            query = cand.source_query or profile.preferred_degree_query
            # 1. Exact / canonical degree & level matching
            prog_match = match_program_title(
                query=query,
                program_title=cand.program_title,
                program_level=cand.level,
                expected_level=effective_level,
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

            if profile.preferred_city is not None and not profile.preferred_cities and not profile.willing_to_relocate:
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

            if profile.preferred_cities and not profile.willing_to_relocate:
                wanted = {c.strip().lower() for c in profile.preferred_cities if c.strip()}
                if campus_city is None:
                    excluded_by_inst.setdefault(
                        cand.institution_id,
                        ExcludedCandidateSummary(
                            institution_id=cand.institution_id,
                            institution_name=cand.institution_name,
                            program_title=cand.program_title,
                            exclusion_reason=(
                                "Campus city is missing/unresolved; cannot verify match for the requested cities."
                            ),
                        ),
                    )
                    continue
                if campus_city.lower() not in wanted:
                    excluded_by_inst.setdefault(
                        cand.institution_id,
                        ExcludedCandidateSummary(
                            institution_id=cand.institution_id,
                            institution_name=cand.institution_name,
                            program_title=cand.program_title,
                            exclusion_reason=(
                                f"Campus city '{campus_city}' is not among the requested cities."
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
            if (profile.preferred_province or profile.preferred_city or profile.preferred_cities) and not profile.willing_to_relocate:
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
                # Surfaced separately as an explained result (max 3, below);
                # never mixed into the ranked recommendations.
                if cand.institution_id not in ineligible_by_inst:
                    explained = self._score_candidate(
                        profile, cand, evaluation, prog_match,
                        fee_by_offering=fee_by_offering,
                        fee_by_institution=fee_by_institution,
                        scholarship_counts=scholarship_counts,
                    )
                    explained.recommendation_category = "ineligible_explained"
                    explained.ranking_score = 0.0
                    ineligible_by_inst[cand.institution_id] = explained
                continue

            # 6. Deterministic weighted scoring (only valid remaining candidates)
            item = self._score_candidate(
                profile, cand, evaluation, prog_match,
                fee_by_offering=fee_by_offering,
                fee_by_institution=fee_by_institution,
                scholarship_counts=scholarship_counts,
            )
            amount = _semester_fee(fee_by_offering.get(cand.offering_id))
            if amount is not None and profile.budget_pkr_per_semester is not None and amount > profile.budget_pkr_per_semester:
                excluded_by_inst[cand.institution_id] = ExcludedCandidateSummary(
                    institution_id=cand.institution_id,
                    institution_name=cand.institution_name,
                    program_title=cand.program_title,
                    exclusion_reason=f"Published semester fee of PKR {amount:,.0f} exceeds your maximum budget.",
                )
                continue
            if cand.is_alternative:
                item.recommendation_category = "alternative_pathway"
            else:
                item.recommendation_category = CATEGORY_FOR_STATUS[evaluation.overall_status]
            tier_val = TIER_RANK.get(evaluation.overall_status, 0)
            campus_resolved = not cand.is_campus_unresolved and cand.campus_id is not None
            scored_by_key.setdefault((cand.institution_id, cand.is_alternative), []).append(
                (item, tier_val, campus_resolved)
            )

        # 7. Deduplicate per institution (pick best matching campus/offering, preserve alternative qualifying campuses)
        best_per_inst: list[tuple[GuidanceRecommendationItem, int, bool]] = []
        for (inst_id, _is_alt), entries in scored_by_key.items():
            excluded_by_inst.pop(inst_id, None)
            entries.sort(
                key=lambda x: (
                    -x[1],
                    -x[0].score_breakdown["fee_affordability"],
                    -x[0].ranking_score,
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

        # 8. Group into categories (max 3 per category, never padded), ordered
        # strong_match -> suitable -> needs_more_information -> alternative_pathway.
        top_items: list[GuidanceRecommendationItem] = []
        for category in CATEGORY_ORDER:
            bucket = sorted(
                (x for x in best_per_inst if x[0].recommendation_category == category),
                key=lambda x: (
                    -x[1],
                    -x[0].score_breakdown["fee_affordability"],
                    -x[0].ranking_score,
                    not x[2],
                    x[0].institution_name.lower(),
                ),
            )
            top_items.extend(x[0] for x in bucket[:max_results])

        ineligible_explained = [
            item
            for _, item in sorted(ineligible_by_inst.items(), key=lambda kv: kv[1].institution_name.lower())
        ][:MAX_INELIGIBLE_EXPLAINED]

        insufficient_notice = None
        if not top_items:
            insufficient_notice = (
                "No matching universities met your exact degree, campus location, budget and eligibility filters in the current dataset."
            )
            if ineligible_explained:
                insufficient_notice += (
                    " Some universities were evaluated but found ineligible; see ineligible_explained for the reasons."
                )
        elif len(top_items) < max_results and not any(
            it.recommendation_category == "alternative_pathway" for it in top_items
        ):
            insufficient_notice = (
                f"Only {len(top_items)} distinct university match(es) met your exact criteria; "
                "fewer than 3 results are returned rather than padding with unrelated degrees or locations."
            )
        elif all(it.overall_status == "INSUFFICIENT_INFORMATION" for it in top_items):
            insufficient_notice = (
                "We could not confirm every admission requirement for these programs. "
                "Review the missing details with each admissions office."
            )

        return GuidanceRecommendationResponse(
            admission_checks=compare(profile),
            algorithm_version=ALGORITHM_VERSION,
            scoring_version=SCORING_VERSION,
            data_visibility_scope=scope,
            is_preview_data=(scope == "preview"),
            calculated_percentage=profile.calculated_percentage,
            ssc_percentage=profile.ssc_percentage,
            total_candidates_evaluated=len(candidates),
            recommendations=top_items,
            excluded_candidates=list(excluded_by_inst.values()),
            ineligible_explained=ineligible_explained,
            candidates_truncated=candidates_truncated,
            insufficient_data_notice=insufficient_notice,
            governance_notice=_governance_notice(view_prefix),
        )

    def _score_candidate(
        self,
        profile: StudentGuidanceProfile,
        cand: CandidateRecord,
        ev: ProgramEligibilityEvaluation,
        prog_match: ProgramMatchResult,
        *,
        fee_by_offering: dict[uuid.UUID, FeeSummary] | None = None,
        fee_by_institution: dict[uuid.UUID, FeeSummary] | None = None,
        scholarship_counts: dict[uuid.UUID, int] | None = None,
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
        elif profile.preferred_cities and campus_city and campus_city.lower() in {c.strip().lower() for c in profile.preferred_cities}:
            loc_raw = 1.0
            pref_matches.append(f"Campus city matches requested city '{campus_city}'.")
        elif profile.preferred_province and campus_prov == profile.preferred_province:
            loc_raw = 0.70
            pref_matches.append(f"Campus province matches '{campus_prov}'.")
            if profile.preferred_city:
                pref_mismatches.append(f"Campus city is '{campus_city or 'unspecified'}' rather than '{profile.preferred_city}'.")
        elif profile.preferred_province is None and profile.preferred_city is None and not profile.preferred_cities:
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

        # --- Verified fee / scholarship / study-mode data (soft bonuses) ---
        fee_summary: FeeSummary | None = None
        if fee_by_offering and cand.offering_id is not None:
            fee_summary = fee_by_offering.get(cand.offering_id)
        scholarship_count = int((scholarship_counts or {}).get(cand.institution_id, 0))
        fee_bonus = 0.0
        amount = _semester_fee(fee_summary)
        if profile.budget_pkr_per_semester is not None:
            if amount is None:
                pref_mismatches.append("Confirm this program’s semester fee before budgeting. No comparable PKR fee is available.")
            elif amount <= profile.budget_pkr_per_semester:
                fee_bonus = FEE_AFFORDABILITY_BONUS
                pref_matches.append(f"Published semester fee of PKR {amount:,.0f} fits your budget.")
        if profile.hostel_required:
            pref_mismatches.append("Confirm hostel availability directly with the campus.")
        if profile.scholarship_required and not scholarship_count:
            pref_mismatches.append("Scholarship availability is unconfirmed.")
        breakdown["fee_affordability"] = round(fee_bonus, 4)

        scholarship_bonus = 0.0
        if profile.scholarship_required and scholarship_count > 0:
            scholarship_bonus = SCHOLARSHIP_BONUS
            pref_matches.append(f"{scholarship_count} published scholarship(s) at this institution.")
        breakdown["scholarship_availability"] = round(scholarship_bonus, 4)

        mode_bonus = 0.0
        wanted_mode = _normalised_mode(profile.preferred_mode)
        if wanted_mode and cand.mode and cand.mode.strip().lower() == wanted_mode:
            mode_bonus = STUDY_MODE_BONUS
            pref_matches.append(f"Study mode matches '{wanted_mode}'.")
        elif wanted_mode:
            pref_mismatches.append("Your preferred study mode is unconfirmed for this offering.")
        breakdown["study_mode_match"] = round(mode_bonus, 4)

        total_score = round(sum(breakdown.values()), 4)
        total_score = max(0.0, min(1.0, total_score))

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
            fees=fee_summary,
            scholarships_available=scholarship_count > 0,
            scholarship_count=scholarship_count,
        )
