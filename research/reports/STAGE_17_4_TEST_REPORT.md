# Stage 17.4 — Test Report

**Date:** 2026-12-05  
**Test File:** [test_stage17_4_career_guidance.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/tests/test_stage17_4_career_guidance.py)

---

## 1. Test Execution Summary
- **Stage 17.4 Deterministic Suite:** `pytest tests/test_stage17_4_career_guidance.py -v` -> **13 passed, 0 failed** (`1.56s`).
- **Full Backend Regression Suite:** `pytest -q` -> **17 passed, 0 failed** (`5.27s`).
- **Frontend Regression Build:** `tsc -b && vite build` -> **exited 0** (`2.74s`).

---

## 2. Deterministic Scenario Coverage (`TC-01` to `TC-12` + Isolation)
1. `test_tc01_fsc_pre_eng_bs_cs_eligible` — FSc Pre-Engineering -> BS CS -> `ELIGIBLE`.
2. `test_tc02_fsc_pre_med_bs_cs_conditional_vs_excluded` — Pre-Medical conditionally eligible where Math deficiency allowed; excluded where disallowed.
3. `test_tc03_ics_bs_ai_eligible` — ICS -> BS AI -> `ELIGIBLE`.
4. `test_tc04_alevel_ibcc_equivalence` — A-Level `ELIGIBLE` (with IBCC), `CONDITIONALLY_ELIGIBLE` (pending), `INELIGIBLE` (`False`).
5. `test_tc05_below_minimum_marks_excluded` — Below min marks -> `INELIGIBLE` & excluded.
6. `test_tc06_missing_required_subject_ineligible` — Missing Mathematics without deficiency -> `INELIGIBLE`.
7. `test_tc07_missing_entry_test_conditional` — Missing entry test -> `CONDITIONALLY_ELIGIBLE`.
8. `test_tc08_public_sector_filter` — `preferred_sector="public"` excludes private universities.
9. `test_tc09_province_filter_no_relocate` — `willing_to_relocate=False` excludes out-of-province institutions.
10. `test_tc10_fewer_than_three_and_deduplicates_campuses` — Returns `< 3` when fewer match; deduplicates multiple campuses into `alternative_campuses`.
11. `test_tc11_unknown_never_eligible` — Unpopulated `structured_criteria` or `0` rules -> `INSUFFICIENT_INFORMATION` (never `ELIGIBLE`).
12. `test_tc12_invalid_marks_rejected` — Invalid marks / partial SSC / blank degree query rejected by Pydantic v2 (`ValidationError`).
13. `test_api_career_guidance_public_vs_preview_isolation` — `/public/career-guidance/*` returns `0` draft records (`data_visibility_scope="published"`); `/preview/career-guidance/*` labels `is_preview_data=True` and never marks unpopulated DB rules as `ELIGIBLE`.
