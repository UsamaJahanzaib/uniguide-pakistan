# Stage 17.6 — Evaluator Safety Report

**Date:** 2026-12-06  
**Component Audited & Hardened:** [eligibility_evaluator.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/eligibility_evaluator.py)

---

## 1. Defect Discovered & Narrow Safety Fix Implemented
- **Finding:** `select_applicable_rule` previously sorted `institution_or_level_wide` rules (`offering_id IS NULL`) by `str(rule_id)` without filtering out graduate-only rules (`16 year`, `18 year`, `MPhil`, `PhD`, `GAT-General`, `GAT-Subject`, `HAT`, `CGPA`, `pt=ms`, `pt=phd`). For institutions mixing graduate and undergraduate `institution_or_level_wide` rules (e.g., Air University, QAU), graduate wording could surface on undergraduate evaluations.
- **Fix:** Added `is_graduate_only_rule(rule)` and updated `select_applicable_rule(..., candidate_level=candidate.level)` to exclude graduate-only `institution_or_level_wide` rules when evaluating `undergraduate` candidates, emitting a `GRADUATE_RULES_EXCLUDED` caveat if only graduate rules exist.

## 2. Eight Safety Guarantees Verified
1. `NULL` `structured_criteria` -> `INSUFFICIENT_INFORMATION` (never `SATISFIED`).
2. `institution_or_level_wide` rules never silently convert to `offering_specific`.
3. Graduate-only `institution_or_level_wide` rules excluded from undergraduate candidates.
4. Multiple `institution_or_level_wide` rules flag `MULTIPLE_LEVEL_WIDE_RULES` (`CONDITIONAL` / `UNKNOWN`).
5. Historical (`< 2025`) and stale (`stale_open_claim`, `unknown_undated`) evidence surfaced as `CONDITIONAL` (never `SATISFIED`).
6. Conditional requirements (entry test, Math deficiency, IBCC equivalence) remain `CONDITIONAL`.
7. Missing `source_url` or missing `academic_session` remain `UNKNOWN`.
8. Minimum eligibility is never presented as merit or admission probability.
