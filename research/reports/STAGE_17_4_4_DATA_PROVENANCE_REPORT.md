# Stage 17.4.4 — Data Provenance & Session Validity Report

**Date:** 2026-12-05

---

## 1. Provenance & Session Capabilities Verified
- Every `ProgramEligibilityEvaluation` preserves `rule_id`, `scope_type`, `academic_session`, `official_wording`, `structured_criteria_populated`, and `ProvenanceRef` (`source_url`, `retrieved_at`, `provenance_status`).
- Live `preview_*` queries distinguish `admission_status = "currently_open"` (`Air University`, `COMSATS`) from `None` (`NUML`, `UET Abbottabad`).

## 2. Provenance & Session Limitations Discovered (`MEDIUM`)
- **`DEF-17.4.4-02` (`MEDIUM`):** `EligibilityEvaluator._check_rule_verification_and_session` checks whether `structured_criteria` is populated and flags multiple `institution_or_level_wide` rules, but does **not** yet validate `academic_session` currency against the current date or surface `effective_admission_state` (`stale_open_claim`, `unknown_undated`) inside `dimension_checks`.
- **Catalog Data Limitation:** `182` `eligibility_rules.structured_criteria` rows remain `NULL` in `uniguide_preview_dev` and `uniguide_test_6b` pending Stage 17.3.1 human authorization.
