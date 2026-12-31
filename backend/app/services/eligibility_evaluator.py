"""Deterministic 10-dimension EligibilityEvaluator for Stage 17.4 Career Guidance."""

from dataclasses import dataclass
from decimal import Decimal
from app.services import bscs
import uuid

from app.schemas.career_guidance import (
    EligibilityOutcome,
    ProgramEligibilityEvaluation,
    RequirementCheckResult,
    RequirementStatus,
    RuleMetadataOut,
    StudentGuidanceProfile,
)
from app.schemas.common import CaveatItem, ProvenanceRef


@dataclass(frozen=True)
class CandidateRecord:
    """Normalized read-only candidate row from published_*/preview_* views or isolated test fixtures."""

    institution_id: uuid.UUID
    institution_name: str
    institution_slug: str
    sector: str
    province_territory: str
    city: str | None
    program_id: uuid.UUID
    program_title: str
    normalized_title: str
    discipline_broad: str | None
    level: str
    offering_id: uuid.UUID | None
    campus_id: uuid.UUID | None
    campus_name: str | None
    is_campus_unresolved: bool
    admission_status: str | None = None
    has_classification_caveat: bool = False
    # Catalog study mode of the offering/program (on_campus | online |
    # hybrid), where populated; None means unrecorded, never assumed.
    mode: str | None = None
    # Which degree query fetched this candidate (primary vs an alternative
    # degree query). Set by the repository; defaults keep existing
    # positional/keyword constructions working unchanged.
    source_query: str | None = None
    is_alternative: bool = False


@dataclass(frozen=True)
class EligibilityRuleRecord:
    """Normalized read-only eligibility rule row from published_*/preview_* views or isolated test fixtures."""

    rule_id: uuid.UUID
    institution_id: uuid.UUID
    offering_id: uuid.UUID | None
    scope_type: str
    academic_session: str | None
    applicant_qualification: str | None
    minimum_marks_percent: float | None
    minimum_grade: str | None
    entry_test_name: str | None
    entry_test_minimum: float | None
    entry_test_weight_percent: float | None
    official_wording: str | None
    structured_criteria: dict | None
    source_url: str | None
    retrieved_at: object | None = None


def _normalize_test_name(value: str) -> str:
    import re

    cleaned = re.sub(r"[^a-z0-9\s]+", " ", value.lower())
    return re.sub(r"\s+", " ", cleaned).strip()


_GENERIC_TEST_WORDS = frozenset({"test", "exam", "entry", "admission", "university", "institutional"})


def _test_name_tokens(value: str) -> frozenset[str]:
    return frozenset(
        t for t in _normalize_test_name(value).split() if t not in _GENERIC_TEST_WORDS
    )


def _test_names_match(student_test: str, required_test: str) -> bool:
    """Preserve test variants. A generic or incomplete label cannot prove a named test."""
    student = _normalize_test_name(student_test)
    required = _normalize_test_name(required_test)
    if student and student == required:
        return True
    left, right = _test_name_tokens(student), _test_name_tokens(required)
    if not left or not right:
        return False
    if "nat" in left and "nat" in right:
        return left - {"nts"} == right - {"nts"}
    return left == right


def _split_test_alternatives(test_name: str) -> list[str]:
    import re

    parts = re.split(r"\s*/\s*|\s*,\s*|\s*;\s*|\s+or\s+", test_name)
    return [p.strip() for p in parts if p and p.strip()]


def is_graduate_only_rule(rule: EligibilityRuleRecord) -> bool:
    """Return True when an institution-wide rule clearly targets MS/MPhil/PhD rather than undergraduate."""
    blob = " ".join([
        str(rule.applicant_qualification or ""),
        str(rule.official_wording or ""),
        str(rule.entry_test_name or ""),
        str(rule.source_url or ""),
        str(rule.minimum_grade or ""),
    ]).lower()
    ug_markers = ("hssc", "fsc", "intermediate", "12 year", "12-year", "a-level", "pt=bs", "undergraduate", "usat", "hec lat", "nts nat")
    if any(m in blob for m in ug_markers):
        return False
    grad_markers = (
        "16 year",
        "16-year",
        "18 year",
        "18-year",
        "mphil",
        "m.phil",
        "phd",
        "ph.d",
        "gat-general",
        "gat general",
        "gat-subject",
        "gat subject",
        "gre subject",
        "hat-1",
        "hat-2",
        "hat-3",
        "hat-subject",
        "pt=ms",
        "pt=phd",
        "cgpa",
    )
    return any(m in blob for m in grad_markers)


def select_applicable_rule(
    offering_id: uuid.UUID | None,
    rules: list[EligibilityRuleRecord],
    *,
    candidate_level: str = "undergraduate",
) -> tuple[EligibilityRuleRecord | None, bool, bool]:
    """Select the highest-precedence rule: offering_specific > institution_or_level_wide.

    Returns (selected_rule, has_multiple_unlinked_rules, graduate_only_excluded).
    Never applies graduate-only institution-wide rules to undergraduate candidates.
    """
    if not rules:
        return None, False, False

    if offering_id is not None:
        offering_rules = [r for r in rules if r.offering_id == offering_id]
        if offering_rules:
            structured = [r for r in offering_rules if isinstance(r.structured_criteria, dict) and r.structured_criteria]
            chosen = structured[0] if structured else sorted(offering_rules, key=lambda r: str(r.rule_id))[0]
            return chosen, len(offering_rules) > 1, False

    inst_rules = [r for r in rules if r.offering_id is None]
    if not inst_rules:
        return None, False, False

    grad_excluded = False
    if candidate_level.lower() == "undergraduate":
        filtered = [r for r in inst_rules if not is_graduate_only_rule(r)]
        if len(filtered) < len(inst_rules):
            grad_excluded = True
        inst_rules = filtered
        if not inst_rules:
            return None, False, True

    structured = [r for r in inst_rules if isinstance(r.structured_criteria, dict) and r.structured_criteria]
    chosen = structured[0] if structured else sorted(inst_rules, key=lambda r: str(r.rule_id))[0]
    return chosen, len(inst_rules) > 1, grad_excluded


class EligibilityEvaluator:
    """Pure, deterministic, non-speculative evaluator across 10 independent dimensions."""

    def evaluate(
        self,
        profile: StudentGuidanceProfile,
        candidate: CandidateRecord,
        rules: list[EligibilityRuleRecord],
    ) -> ProgramEligibilityEvaluation:
        rule, multi_rule_ambiguity, grad_excluded = select_applicable_rule(
            candidate.offering_id, rules, candidate_level=candidate.level
        )
        checks: list[RequirementCheckResult] = []
        caveats: list[CaveatItem] = []

        if grad_excluded:
            caveats.append(
                CaveatItem(
                    code="GRADUATE_RULES_EXCLUDED",
                    severity="info",
                    message="Graduate/doctoral institution-wide rules were excluded from undergraduate evaluation.",
                )
            )

        if candidate.has_classification_caveat:
            caveats.append(
                CaveatItem(
                    code="CLASSIFICATION_PENDING",
                    severity="info",
                    message="Institution charter classification is pending.",
                )
            )
        if candidate.is_campus_unresolved or candidate.campus_id is None:
            caveats.append(
                CaveatItem(
                    code="CAMPUS_UNRESOLVED",
                    severity="warning",
                    message="Campus assignment is unresolved in the source catalog.",
                )
            )

        if rule is None:
            checks = self._build_no_rule_checks(candidate)
            caveats.append(
                CaveatItem(
                    code="ELIGIBILITY_UNVERIFIED",
                    severity="warning",
                    message="No verified eligibility rule is linked to this institution or program offering.",
                )
            )
            self._check_bscs_floors(profile, candidate, checks)
            return self._assemble_result(candidate, None, checks, caveats)

        sc = rule.structured_criteria if isinstance(rule.structured_criteria, dict) and rule.structured_criteria else None
        if sc is None:
            caveats.append(
                CaveatItem(
                    code="STRUCTURED_CRITERIA_UNPOPULATED",
                    severity="warning",
                    message="Structured subject and qualification criteria are not yet populated; unverified dimensions remain UNKNOWN.",
                )
            )
        if multi_rule_ambiguity:
            caveats.append(
                CaveatItem(
                    code="MULTIPLE_LEVEL_WIDE_RULES",
                    severity="info",
                    message="Multiple institution-level rules exist; program-specific verification is recommended.",
                )
            )

        checks.append(self._check_qualification(profile, sc))
        checks.append(self._check_subject_group(profile, sc))
        checks.append(self._check_required_subjects(profile, sc))
        checks.append(self._check_minimum_percentage(profile, rule, sc))
        checks.append(self._check_ssc_requirement(profile, sc))
        checks.append(self._check_hssc_requirement(profile, rule, sc))
        checks.append(self._check_entry_test(profile, rule, sc))
        checks.append(self._check_math_deficiency(profile, sc))
        checks.append(self._check_offering_availability(candidate))
        checks.append(self._check_rule_verification_and_session(candidate, rule, sc, multi_rule_ambiguity))

        self._check_bscs_floors(profile, candidate, checks)
        return self._assemble_result(candidate, rule, checks, caveats)

    @staticmethod
    def _check_bscs_floors(profile, candidate, checks):
        if candidate.level != "undergraduate" or not bscs.is_bscs(candidate.program_title):
            return
        info = bscs.check(profile, candidate.institution_slug)
        if not info:
            return
        for i, current in enumerate(checks):
            if current.dimension == "required_subjects" and candidate.institution_slug == bscs.GIKI:
                below, pending = bscs.giki_subjects(profile)
                if below or (pending and current.status != "NOT_SATISFIED"):
                    checks[i] = RequirementCheckResult(
                        dimension=current.dimension, status="NOT_SATISFIED" if below else "UNKNOWN",
                        detail=" ".join(below or pending), evidence_field=info.source,
                    )
                continue
            if current.status == "NOT_SATISFIED":
                continue
            if current.dimension == "minimum_percentage" and profile.result_status == "completed":
                value = bscs.percent(profile.obtained_marks, profile.total_marks)
                floor = info.minimum_hssc
            elif current.dimension == "ssc_requirement" and info.minimum_ssc and profile.ssc_total_marks is not None:
                value = bscs.percent(profile.ssc_obtained_marks, profile.ssc_total_marks)
                floor = info.minimum_ssc
            else:
                continue
            if value < floor or current.status == "UNKNOWN":
                checks[i] = RequirementCheckResult(
                    dimension=current.dimension, status="NOT_SATISFIED" if value < floor else "SATISFIED",
                    detail=f"{info.institution} BSCS minimum {floor}% ({info.source})",
                    evidence_field=info.source,
                )

    def _build_no_rule_checks(self, candidate: CandidateRecord) -> list[RequirementCheckResult]:
        dims = [
            ("qualification_compatibility", "No eligibility rule found for qualification check."),
            ("subject_group_compatibility", "No eligibility rule found for subject-group check."),
            ("required_subjects", "No eligibility rule found for required-subjects check."),
            ("minimum_percentage", "No minimum percentage threshold recorded."),
            ("ssc_requirement", "No SSC requirement recorded."),
            ("hssc_requirement", "No HSSC requirement recorded."),
            ("entry_test_requirement", "No entry-test requirement recorded."),
            ("math_deficiency_remedial", "No Math deficiency policy recorded."),
        ]
        checks = [
            RequirementCheckResult(dimension=d, status="UNKNOWN", detail=msg, evidence_field="eligibility_rules")
            for d, msg in dims
        ]
        checks.append(self._check_offering_availability(candidate))
        checks.append(
            RequirementCheckResult(
                dimension="rule_verification_and_session",
                status="UNKNOWN",
                detail="No verified eligibility rule exists for this program.",
                evidence_field="eligibility_rules",
            )
        )
        return checks

    def _check_qualification(self, profile: StudentGuidanceProfile, sc: dict | None) -> RequirementCheckResult:
        if sc is None:
            return RequirementCheckResult(
                dimension="qualification_compatibility",
                status="UNKNOWN",
                detail="Structured qualification list is not populated in the database.",
                evidence_field="structured_criteria.required_qualifications",
            )
        allowed = sc.get("required_qualifications") or sc.get("education_levels") or []
        if not allowed:
            return RequirementCheckResult(
                dimension="qualification_compatibility",
                status="UNKNOWN",
                detail="No structured qualification list specified.",
                evidence_field="structured_criteria.required_qualifications",
            )
        allowed_norm = {str(x).strip().lower() for x in allowed}
        if profile.qualification.lower() in allowed_norm:
            if profile.qualification == "a_level" and sc.get("ibcc_equivalence_required", True):
                if profile.ibcc_equivalence_available is False:
                    return RequirementCheckResult(
                        dimension="qualification_compatibility",
                        status="NOT_SATISFIED",
                        detail="A-Level qualification requires an IBCC equivalence certificate.",
                        evidence_field="structured_criteria.ibcc_equivalence_required",
                    )
                if profile.ibcc_equivalence_available is None:
                    return RequirementCheckResult(
                        dimension="qualification_compatibility",
                        status="CONDITIONAL",
                        detail="A-Level accepted subject to providing an official IBCC equivalence certificate.",
                        evidence_field="structured_criteria.ibcc_equivalence_required",
                    )
            return RequirementCheckResult(
                dimension="qualification_compatibility",
                status="SATISFIED",
                detail=f"Qualification '{profile.qualification}' is explicitly accepted.",
                evidence_field="structured_criteria.required_qualifications",
            )
        return RequirementCheckResult(
            dimension="qualification_compatibility",
            status="NOT_SATISFIED",
            detail=f"Qualification '{profile.qualification}' is not in accepted qualifications ({', '.join(allowed)}).",
            evidence_field="structured_criteria.required_qualifications",
        )

    def _check_subject_group(self, profile: StudentGuidanceProfile, sc: dict | None) -> RequirementCheckResult:
        if sc is None:
            return RequirementCheckResult(
                dimension="subject_group_compatibility",
                status="UNKNOWN",
                detail="Allowed/excluded subject groups are not structured in the database.",
                evidence_field="structured_criteria.allowed_subject_groups",
            )
        excluded = {str(x).strip().lower() for x in (sc.get("excluded_subject_groups") or [])}
        if profile.subject_group.lower() in excluded:
            return RequirementCheckResult(
                dimension="subject_group_compatibility",
                status="NOT_SATISFIED",
                detail=f"Subject group '{profile.subject_group}' is explicitly excluded.",
                evidence_field="structured_criteria.excluded_subject_groups",
            )
        allowed = [str(x).strip().lower() for x in (sc.get("allowed_subject_groups") or [])]
        if not allowed:
            return RequirementCheckResult(
                dimension="subject_group_compatibility",
                status="UNKNOWN",
                detail="Allowed subject groups are not specified in structured_criteria.",
                evidence_field="structured_criteria.allowed_subject_groups",
            )
        if "any" in allowed or profile.subject_group.lower() in allowed:
            return RequirementCheckResult(
                dimension="subject_group_compatibility",
                status="SATISFIED",
                detail=f"Subject group '{profile.subject_group}' is compatible.",
                evidence_field="structured_criteria.allowed_subject_groups",
            )
        if profile.subject_group == "pre_medical" and sc.get("pre_medical_allowed") is True:
            return RequirementCheckResult(
                dimension="subject_group_compatibility",
                status="CONDITIONAL",
                detail="Pre-Medical subject group is conditionally allowed subject to Mathematics deficiency/remedial requirements.",
                evidence_field="structured_criteria.pre_medical_allowed",
            )
        return RequirementCheckResult(
            dimension="subject_group_compatibility",
            status="NOT_SATISFIED",
            detail=f"Subject group '{profile.subject_group}' is not among accepted groups ({', '.join(allowed)}).",
            evidence_field="structured_criteria.allowed_subject_groups",
        )

    def _check_required_subjects(self, profile: StudentGuidanceProfile, sc: dict | None) -> RequirementCheckResult:
        if sc is None:
            return RequirementCheckResult(
                dimension="required_subjects",
                status="UNKNOWN",
                detail="Required HSSC subjects are not structured in the database.",
                evidence_field="structured_criteria.required_subjects",
            )
        req_subjects = [str(s).strip() for s in (sc.get("required_subjects") or []) if str(s).strip()]
        if not req_subjects:
            return RequirementCheckResult(
                dimension="required_subjects",
                status="NOT_APPLICABLE",
                detail="No specific HSSC subject prerequisites are required.",
                evidence_field="structured_criteria.required_subjects",
            )
        student_subjects = {s.lower() for s in profile.subjects}
        # Infer standard subjects from explicit FSc Pre-Eng / ICS only when user also didn't omit them,
        # or evaluate strictly against provided subjects + clear standard group definitions.
        if not student_subjects:
            if profile.subject_group == "pre_engineering":
                student_subjects = {"mathematics", "physics", "chemistry"}
            elif profile.subject_group == "ics_math_physics":
                student_subjects = {"mathematics", "physics", "computer science"}
            elif profile.subject_group == "ics_math_stats":
                student_subjects = {"mathematics", "statistics", "computer science"}
            elif profile.subject_group == "pre_medical":
                student_subjects = {"biology", "physics", "chemistry"}

        if not student_subjects:
            return RequirementCheckResult(
                dimension="required_subjects",
                status="UNKNOWN",
                detail=f"Individual subjects were not provided to verify prerequisites: {', '.join(req_subjects)}.",
                evidence_field="structured_criteria.required_subjects",
            )

        missing = [req for req in req_subjects if req.lower() not in student_subjects]
        if not missing:
            return RequirementCheckResult(
                dimension="required_subjects",
                status="SATISFIED",
                detail=f"All required subjects satisfied ({', '.join(req_subjects)}).",
                evidence_field="structured_criteria.required_subjects",
            )
        # Check if missing only Mathematics and pre_medical/math deficiency pathway is allowed
        if missing == ["Mathematics"] and (sc.get("pre_medical_allowed") is True or sc.get("deficiency_courses")):
            return RequirementCheckResult(
                dimension="required_subjects",
                status="CONDITIONAL",
                detail="Mathematics prerequisite missing, but institution allows conditional entry with Math deficiency courses.",
                evidence_field="structured_criteria.deficiency_courses",
            )
        return RequirementCheckResult(
            dimension="required_subjects",
            status="NOT_SATISFIED",
            detail=f"Missing required subject(s): {', '.join(missing)}.",
            evidence_field="structured_criteria.required_subjects",
        )

    def _check_minimum_percentage(
        self,
        profile: StudentGuidanceProfile,
        rule: EligibilityRuleRecord,
        sc: dict | None,
    ) -> RequirementCheckResult:
        min_pct = rule.minimum_marks_percent
        if min_pct is None and sc is not None:
            raw_min = sc.get("min_hssc_percentage")
            min_pct = float(raw_min) if raw_min is not None else None
        if min_pct is None:
            return RequirementCheckResult(
                dimension="minimum_percentage",
                status="UNKNOWN",
                detail="Minimum required percentage is not recorded for this rule.",
                evidence_field="minimum_marks_percent",
            )
        pct = profile.calculated_percentage
        # Compare raw marks before display rounding, including fractional marks.
        if Decimal(str(profile.obtained_marks)) * 100 < Decimal(str(min_pct)) * Decimal(str(profile.total_marks)):
            return RequirementCheckResult(
                dimension="minimum_percentage",
                status="NOT_SATISFIED",
                detail=f"HSSC marks {profile.obtained_marks}/{profile.total_marks} are below required minimum {min_pct:.2f}%.",
                evidence_field="minimum_marks_percent",
            )
        if profile.result_status in ("awaiting_results", "expected_marks"):
            return RequirementCheckResult(
                dimension="minimum_percentage",
                status="CONDITIONAL",
                detail=f"Expected percentage {pct:.2f}% meets minimum {min_pct:.2f}%, subject to final declared results.",
                evidence_field="minimum_marks_percent",
            )
        return RequirementCheckResult(
            dimension="minimum_percentage",
            status="SATISFIED",
            detail=f"Calculated percentage {pct:.2f}% meets required minimum {min_pct:.2f}%.",
            evidence_field="minimum_marks_percent",
        )

    def _check_ssc_requirement(self, profile: StudentGuidanceProfile, sc: dict | None) -> RequirementCheckResult:
        if sc is None:
            return RequirementCheckResult(
                dimension="ssc_requirement",
                status="UNKNOWN",
                detail="SSC (Matric) minimum percentage requirement is not structured in the database.",
                evidence_field="structured_criteria.min_ssc_percentage",
            )
        min_ssc = sc.get("min_ssc_percentage")
        if min_ssc is None:
            return RequirementCheckResult(
                dimension="ssc_requirement",
                status="NOT_APPLICABLE",
                detail="No explicit SSC minimum percentage threshold specified.",
                evidence_field="structured_criteria.min_ssc_percentage",
            )
        min_ssc_f = float(min_ssc)
        if profile.ssc_percentage is None:
            return RequirementCheckResult(
                dimension="ssc_requirement",
                status="UNKNOWN",
                detail=f"SSC minimum {min_ssc_f:.2f}% is required, but SSC marks were not provided.",
                evidence_field="structured_criteria.min_ssc_percentage",
            )
        if Decimal(str(profile.ssc_obtained_marks)) * 100 < Decimal(str(min_ssc_f)) * Decimal(str(profile.ssc_total_marks)):
            return RequirementCheckResult(
                dimension="ssc_requirement",
                status="NOT_SATISFIED",
                detail=f"SSC marks {profile.ssc_obtained_marks}/{profile.ssc_total_marks} are below required {min_ssc_f:.2f}%.",
                evidence_field="structured_criteria.min_ssc_percentage",
            )
        return RequirementCheckResult(
            dimension="ssc_requirement",
            status="SATISFIED",
            detail=f"SSC percentage {profile.ssc_percentage:.2f}% meets required {min_ssc_f:.2f}%.",
            evidence_field="structured_criteria.min_ssc_percentage",
        )

    def _check_hssc_requirement(
        self,
        profile: StudentGuidanceProfile,
        rule: EligibilityRuleRecord,
        sc: dict | None,
    ) -> RequirementCheckResult:
        if profile.qualification == "matric":
            return RequirementCheckResult(
                dimension="hssc_requirement",
                status="NOT_SATISFIED",
                detail="12-year HSSC/equivalent qualification is required for undergraduate degree admission.",
                evidence_field="applicant_qualification",
            )
        if sc is None and rule.minimum_marks_percent is None:
            return RequirementCheckResult(
                dimension="hssc_requirement",
                status="UNKNOWN",
                detail="HSSC threshold details are not available.",
                evidence_field="applicant_qualification",
            )
        if profile.result_status in ("awaiting_results", "expected_marks"):
            return RequirementCheckResult(
                dimension="hssc_requirement",
                status="CONDITIONAL",
                detail="Applicant is awaiting final HSSC results; provisional eligibility only.",
                evidence_field="result_status",
            )
        return RequirementCheckResult(
            dimension="hssc_requirement",
            status="SATISFIED",
            detail=f"12-year HSSC/equivalent record provided ({profile.calculated_percentage:.2f}%).",
            evidence_field="applicant_qualification",
        )

    def _check_entry_test(
        self,
        profile: StudentGuidanceProfile,
        rule: EligibilityRuleRecord,
        sc: dict | None,
    ) -> RequirementCheckResult:
        accepted_tests: list[str] = []
        if sc is not None:
            accepted_tests = [str(t) for t in (sc.get("accepted_tests") or []) if str(t).strip()]
        test_name = rule.entry_test_name
        if not test_name and accepted_tests:
            test_name = ", ".join(accepted_tests)
        if not test_name:
            if sc is not None and sc.get("entry_test_required") is False:
                return RequirementCheckResult(
                    dimension="entry_test_requirement",
                    status="NOT_APPLICABLE",
                    detail="No entry test required.",
                    evidence_field="structured_criteria.entry_test_required",
                )
            return RequirementCheckResult(
                dimension="entry_test_requirement",
                status="UNKNOWN",
                detail="Entry-test requirement is not specified in the database rule.",
                evidence_field="entry_test_name",
            )
        if "waived" in test_name.lower():
            return RequirementCheckResult(
                dimension="entry_test_requirement",
                status="CONDITIONAL",
                detail=f"Session-specific test policy: {test_name}.",
                evidence_field="entry_test_name",
            )
        if profile.entry_test_taken and not profile.entry_test_name and _test_name_tokens(test_name):
            return RequirementCheckResult(
                dimension="entry_test_requirement", status="UNKNOWN",
                detail=f"Provide the test name to verify {test_name}.", evidence_field="entry_test_name",
            )
        if profile.entry_test_taken and profile.entry_test_name:
            alternatives = accepted_tests or _split_test_alternatives(test_name)
            if alternatives and not any(
                _test_names_match(profile.entry_test_name, alt) for alt in alternatives
            ):
                return RequirementCheckResult(
                    dimension="entry_test_requirement",
                    status="UNKNOWN",
                    detail=(
                        f"Student took '{profile.entry_test_name}' but this program "
                        f"requires '{test_name}'; the required test cannot be confirmed taken."
                    ),
                    evidence_field="entry_test_name",
                )
        if not profile.entry_test_taken or profile.entry_test_score_percent is None:
            return RequirementCheckResult(
                dimension="entry_test_requirement",
                status="CONDITIONAL",
                detail=f"Entry test required ({test_name}); score not yet provided.",
                evidence_field="entry_test_name",
            )
        if rule.entry_test_minimum is not None and profile.entry_test_score_percent < rule.entry_test_minimum:
            return RequirementCheckResult(
                dimension="entry_test_requirement",
                status="NOT_SATISFIED",
                detail=f"Entry test score {profile.entry_test_score_percent:.2f}% is below minimum {rule.entry_test_minimum:.2f}% ({test_name}).",
                evidence_field="entry_test_minimum",
            )
        return RequirementCheckResult(
            dimension="entry_test_requirement",
            status="SATISFIED",
            detail=f"Entry test score {profile.entry_test_score_percent:.2f}% provided for {test_name}.",
            evidence_field="entry_test_name",
        )

    def _check_math_deficiency(self, profile: StudentGuidanceProfile, sc: dict | None) -> RequirementCheckResult:
        if sc is None:
            if profile.subject_group == "pre_medical":
                return RequirementCheckResult(
                    dimension="math_deficiency_remedial",
                    status="UNKNOWN",
                    detail="Mathematics deficiency policy for Pre-Medical applicants is not structured in the database.",
                    evidence_field="structured_criteria.deficiency_courses",
                )
            return RequirementCheckResult(
                dimension="math_deficiency_remedial",
                status="UNKNOWN",
                detail="Deficiency/remedial policy is not structured in the database.",
                evidence_field="structured_criteria.deficiency_courses",
            )
        deficiency = sc.get("deficiency_courses")
        if profile.subject_group == "pre_medical" and deficiency:
            return RequirementCheckResult(
                dimension="math_deficiency_remedial",
                status="CONDITIONAL",
                detail=str(deficiency),
                evidence_field="structured_criteria.deficiency_courses",
            )
        return RequirementCheckResult(
            dimension="math_deficiency_remedial",
            status="NOT_APPLICABLE",
            detail="No Mathematics deficiency or remedial requirement triggered for this profile.",
            evidence_field="structured_criteria.deficiency_courses",
        )

    def _check_offering_availability(self, candidate: CandidateRecord) -> RequirementCheckResult:
        if candidate.offering_id is None:
            return RequirementCheckResult(
                dimension="offering_availability",
                status="UNKNOWN",
                detail="No explicit program_offering record is available.",
                evidence_field="program_offerings",
            )
        if candidate.is_campus_unresolved or candidate.campus_id is None:
            return RequirementCheckResult(
                dimension="offering_availability",
                status="CONDITIONAL",
                detail="Program offering exists, but campus resolution is pending.",
                evidence_field="program_offerings.campus_id",
            )
        return RequirementCheckResult(
            dimension="offering_availability",
            status="SATISFIED",
            detail=f"Offered at {candidate.campus_name or candidate.city or 'verified campus'}.",
            evidence_field="program_offerings.offering_id",
        )

    def _check_rule_verification_and_session(
        self,
        candidate: CandidateRecord,
        rule: EligibilityRuleRecord,
        sc: dict | None,
        multi_rule_ambiguity: bool,
    ) -> RequirementCheckResult:
        if sc is None:
            return RequirementCheckResult(
                dimension="rule_verification_and_session",
                status="UNKNOWN",
                detail="Rule exists in catalog, but structured_criteria is unpopulated (awaiting verification/sign-off).",
                evidence_field="structured_criteria",
            )
        if not rule.source_url or not str(rule.source_url).strip():
            return RequirementCheckResult(
                dimension="rule_verification_and_session",
                status="UNKNOWN",
                detail="Missing official source URL; eligibility evidence provenance cannot be verified.",
                evidence_field="source_url",
            )
        session = (rule.academic_session or "").strip()
        if not session:
            return RequirementCheckResult(
                dimension="rule_verification_and_session",
                status="UNKNOWN",
                detail="Undated eligibility rule (academic_session is missing); current-session validity cannot be confirmed.",
                evidence_field="academic_session",
            )
        # Historical academic session check (e.g., 2023-24 or 2024-25)
        year_prefix = session[:4]
        if year_prefix.isdigit() and int(year_prefix) < 2025:
            return RequirementCheckResult(
                dimension="rule_verification_and_session",
                status="CONDITIONAL",
                detail=f"Historical eligibility rule for session '{session}'; verify current admission cycle requirements.",
                evidence_field="academic_session",
            )
        adm_state = (candidate.admission_status or "").strip().lower()
        if adm_state in ("stale_open_claim", "unknown_undated"):
            return RequirementCheckResult(
                dimension="rule_verification_and_session",
                status="CONDITIONAL",
                detail=f"Admission cycle state is '{adm_state}' (stale or undated); confirm active intake dates.",
                evidence_field="effective_admission_state",
            )
        if multi_rule_ambiguity and rule.scope_type == "institution_or_level_wide":
            return RequirementCheckResult(
                dimension="rule_verification_and_session",
                status="CONDITIONAL",
                detail=f"Multiple institution-wide rules exist for session {session}.",
                evidence_field="scope_type",
            )
        return RequirementCheckResult(
            dimension="rule_verification_and_session",
            status="SATISFIED",
            detail=f"Verified structured rule for session {session} ({rule.scope_type}).",
            evidence_field="academic_session",
        )

    def _assemble_result(
        self,
        candidate: CandidateRecord,
        rule: EligibilityRuleRecord | None,
        checks: list[RequirementCheckResult],
        caveats: list[CaveatItem],
    ) -> ProgramEligibilityEvaluation:
        satisfied = [f"{c.dimension}: {c.detail}" for c in checks if c.status == "SATISFIED"]
        unmet = [f"{c.dimension}: {c.detail}" for c in checks if c.status == "NOT_SATISFIED"]
        unknown = [f"{c.dimension}: {c.detail}" for c in checks if c.status == "UNKNOWN"]
        conditional = [f"{c.dimension}: {c.detail}" for c in checks if c.status == "CONDITIONAL"]

        # Never mark ELIGIBLE if any mandatory check is UNKNOWN or NOT_SATISFIED or CONDITIONAL
        if unmet:
            overall: EligibilityOutcome = "INELIGIBLE"
        elif unknown:
            overall = "INSUFFICIENT_INFORMATION"
        elif conditional:
            overall = "CONDITIONALLY_ELIGIBLE"
        else:
            overall = "ELIGIBLE"

        rule_meta = RuleMetadataOut(
            rule_id=rule.rule_id if rule else None,
            scope_type=rule.scope_type if rule else None,
            academic_session=rule.academic_session if rule else None,
            official_wording=rule.official_wording if rule else None,
            structured_criteria_populated=bool(rule and isinstance(rule.structured_criteria, dict) and rule.structured_criteria),
            provenance=ProvenanceRef(
                source_url=rule.source_url,
                retrieved_at=rule.retrieved_at,
                provenance_status="verified" if rule.source_url else "source_unavailable",
            )
            if rule
            else None,
        )

        return ProgramEligibilityEvaluation(
            institution_id=candidate.institution_id,
            institution_name=candidate.institution_name,
            institution_slug=candidate.institution_slug,
            sector=candidate.sector,
            province_territory=candidate.province_territory,
            city=candidate.city,
            program_id=candidate.program_id,
            program_title=candidate.program_title,
            level=candidate.level,
            offering_id=candidate.offering_id,
            campus_id=candidate.campus_id,
            campus_name=candidate.campus_name,
            overall_status=overall,
            dimension_checks=checks,
            satisfied_requirements=satisfied,
            unmet_requirements=unmet,
            unknown_requirements=unknown,
            conditional_requirements=conditional,
            rule_metadata=rule_meta,
            caveats=caveats,
        )
