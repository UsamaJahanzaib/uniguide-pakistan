# Stage 17.6 — Regression Test Report

**Date:** 2026-12-06  
**New Test File:** [test_stage17_6_evaluator_safety.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/tests/test_stage17_6_evaluator_safety.py)

---

## 1. Test Execution Summary
- **Stage 17.6 Evaluator Safety Suite (`pytest tests/test_stage17_6_evaluator_safety.py -v`):** **7 passed, 0 failed** (`3.46s`), verifying:
  - Program-specific vs institution-wide precedence (`test_17_6_program_specific_vs_institution_wide`)
  - Graduate-only exclusion from undergraduate (`test_17_6_graduate_only_rule_excluded_from_undergraduate`, `test_17_6_graduate_rule_skipped_in_favor_of_ug_rule`)
  - Ambiguous/conflicting multi-rule handling (`test_17_6_ambiguous_multi_rule_and_conflicting_rules`)
  - `NULL` `structured_criteria` (`test_17_6_null_structured_criteria_never_satisfied`)
  - Missing source, historical session, stale admission state, conditional entry test, missing subject (`test_17_6_missing_source_historical_stale_conditional_and_missing_subject`)
  - Live preview API Air University check confirming no `GAT-General` / `MPhil` wording surfaces (`test_17_6_api_live_air_university_no_gat_wording`)
- **Full `backend/tests/` Suite (`pytest tests/ -q`):** **76 passed, 0 failed** (`2.93s`).
- **Full Root `tests/` Suite (`pytest -q` against `uniguide_pytest_isolated`):** **17 passed, 0 failed** (`7.33s`).
