# Stage 17.4 — Eligibility Evaluator Specification

**Implementation:** [eligibility_evaluator.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/eligibility_evaluator.py)

---

## 1. Ten Independent Evaluation Dimensions
1. `qualification_compatibility` — Checks `structured_criteria.required_qualifications` (and IBCC equivalence for `a_level`).
2. `subject_group_compatibility` — Checks `allowed_subject_groups`, `excluded_subject_groups`, and `pre_medical_allowed`.
3. `required_subjects` — Verifies `structured_criteria.required_subjects` against `profile.subjects` (or standard Pre-Eng/ICS/Pre-Med definitions); supports conditional Math deficiency when explicitly allowed.
4. `minimum_percentage` — Compares `profile.calculated_percentage` against `rule.minimum_marks_percent` (or `structured_criteria.min_hssc_percentage`).
5. `ssc_requirement` — Compares `profile.ssc_percentage` against `structured_criteria.min_ssc_percentage` when structured.
6. `hssc_requirement` — Rejects `matric`-only profiles; marks `awaiting_results` / `expected_marks` as `CONDITIONAL`.
7. `entry_test_requirement` — Evaluates `entry_test_name`, `entry_test_minimum`, and session waivers (`"waived"`).
8. `math_deficiency_remedial` — Surfaces `structured_criteria.deficiency_courses` as `CONDITIONAL` for `pre_medical` applicants when explicitly permitted.
9. `offering_availability` — Verifies `offering_id` and `campus_id` resolution (`is_campus_unresolved` -> `CONDITIONAL`).
10. `rule_verification_and_session` — Confirms whether `structured_criteria` is populated and flags multiple `institution_or_level_wide` rules.

---

## 2. Non-Speculative Outcome Rules
- Every dimension returns one of: `SATISFIED`, `NOT_SATISFIED`, `UNKNOWN`, `NOT_APPLICABLE`, `CONDITIONAL`.
- **`UNKNOWN` is never converted to `SATISFIED`.**
- **`overall_status` resolution:**
  - Any `NOT_SATISFIED` -> `INELIGIBLE`
  - Else any `UNKNOWN` -> `INSUFFICIENT_INFORMATION`
  - Else any `CONDITIONAL` -> `CONDITIONALLY_ELIGIBLE`
  - Else -> `ELIGIBLE`
