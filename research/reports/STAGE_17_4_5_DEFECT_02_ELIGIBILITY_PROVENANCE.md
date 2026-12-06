# Stage 17.4.5 — Defect 02: Eligibility Provenance & Session Validity (`DEF-17.4.4-02`)

**Date:** 2026-12-05  
**File Modified:** [eligibility_evaluator.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/eligibility_evaluator.py)

---

## 1. Root Cause
`EligibilityEvaluator._check_rule_verification_and_session` previously checked only whether `structured_criteria` was populated and whether multiple `institution_or_level_wide` rules existed, without checking `source_url` presence, `academic_session` presence/currency, or `candidate.admission_status` (`stale_open_claim`, `unknown_undated`).

## 2. Policy & Implementation
Updated `_check_rule_verification_and_session(candidate, rule, sc, multi_rule_ambiguity)`:
- `sc is None` -> `UNKNOWN` (`INSUFFICIENT_INFORMATION`)
- Missing `rule.source_url` -> `UNKNOWN` (`INSUFFICIENT_INFORMATION`)
- Missing/blank `rule.academic_session` (undated rule) -> `UNKNOWN` (`INSUFFICIENT_INFORMATION`)
- Historical `academic_session` (year `< 2025`, e.g., `2023-24`) -> `CONDITIONAL` (`CONDITIONALLY_ELIGIBLE`)
- `candidate.admission_status in ("stale_open_claim", "unknown_undated")` -> `CONDITIONAL` (`CONDITIONALLY_ELIGIBLE`)
- `multi_rule_ambiguity` on `institution_or_level_wide` -> `CONDITIONAL`
- Verified current-session + `source_url` + populated `structured_criteria` -> `SATISFIED`

## 3. Verification
All 7 `test_def02_*` scenarios in [test_stage17_4_5_defect_fixes.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/tests/test_stage17_4_5_defect_fixes.py) passed.
