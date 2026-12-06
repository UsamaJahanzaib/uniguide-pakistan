# Stage 6A — Publication Views Validation Plan

**Target SQL:** [STAGE_6A_PUBLICATION_VIEWS.sql](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_6A_PUBLICATION_VIEWS.sql)  
**Rule:** Do not execute against the staging database during Stage 6A; execute in Stage 6B against a disposable/migration-test PostgreSQL instance.

## Automated View Validation Test Matrix

| View | Test Case | Expected Assertion |
| :--- | :--- | :--- |
| `published_institutions` | Row count & exclusions | `COUNT(*) = 267`; `0` rows with `operational_status = 'suspended'` (`5` excluded); `0` rows with `verification_status = 'needs_review'` (`18` excluded); `51` rows have `has_classification_caveat = TRUE`. |
| `published_campuses` | Physical vs. placeholder separation | `125` `verified_hec_recognized_campus` + `20` `documented_main_campus_parent_hec_listed` = `145` rows; `0` `study_center`, `student_support_center`, `closed`, `restricted`, `suspended`, or `synthesized_main_campus_placeholder` rows. |
| `published_programs` | Parent institution gate | `COUNT(*) = 2,621` (all 20 pilot HEIs are `active + official_listed`). |
| `published_program_offerings` | Unresolved campus preservation | `COUNT(*) = 3,152`; `20` rows have `is_campus_unresolved = TRUE` and `campus_id IS NULL`. |
| `published_accreditations` | Safety exclusions & tiering | `0` rows with `not_accredited` (`233`), `fake_unrecognized` (`38`), `expired` (`42`), `suspended_or_stopped` (`45`), `noc_declined_or_withdrawn` (`3`), `needs_review`/`unknown` (`71`); `compliant_listed`/`recognized_college` (`2,465`) tagged `listed_non_accredited`; undated (`3,478`) tagged `accredited_undated_caution`. |
| `published_admissions` | Date-bound freshness vs `CURRENT_DATE` | `effective_admission_state = 'currently_open'` returns `13` (on `2026-12-02`); `6` expired `open` rows tagged `stale_open_claim`; `5` undated `open` rows tagged `unknown_undated`. |
| `published_fee_schedules` | Session recency flag | `792` rows have `is_current_or_recent_session = TRUE`; `1` pre-2025 row has `FALSE`. |
| `published_scholarships` | Active parent & deadline caveat | `COUNT(*) = 226`; `requires_portal_deadline_verification = TRUE` on all rows. |
