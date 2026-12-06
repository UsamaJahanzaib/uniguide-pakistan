# Stage 14.5 — Architecture Review

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Scope:** Phase 1 Inspection — Admissions, Eligibility, and Deadline Discovery

---

## 1. Backend Data Models & Public Views

### `AdmissionCycle` (`backend/app/models/academics.py:108-127`)
- Columns: `cycle_id`, `institution_id`, `offering_id` (nullable), `academic_session`, `cycle_name`, `intake_name`, `application_open_date`, `application_deadline_date`, `test_date`, `admission_status`, `source_url`, `retrieved_at`.
- Constraint `chk_adm_status`: `admission_status IN ('open', 'announced', 'closed', 'not_announced')`.
- **Important Model Gap:** There is **no** `merit_list_date`, `fee_submission_deadline`, or separate `admission_events` table in the backend schema.

### Public Admission Views (`backend/alembic/versions/0001_stage6b_production_baseline.py:101-137`)
- **`published_current_admissions`:** Emits `effective_admission_state = 'currently_open'` **only** when `admission_status = 'open'`, `application_deadline_date IS NOT NULL`, `application_deadline_date >= CURRENT_DATE`, and `(application_open_date IS NULL OR application_open_date <= CURRENT_DATE)`.
- **`published_historical_admissions`:** Classifies all other published cycles into:
  - `stale_open_claim` (`admission_status = 'open'` and `application_deadline_date < CURRENT_DATE`) -> `STALE_ADMISSION` warning caveat
  - `unknown_undated` (`admission_status = 'open'` and `application_deadline_date IS NULL`) -> `UNDATED_ADMISSION` warning caveat
  - `upcoming` (`admission_status = 'announced'` and deadline is `NULL` or `>= CURRENT_DATE`)
  - `closed` (`admission_status = 'closed'`)
  - `not_announced_or_stale` (all other cases)

### `EligibilityRule` (`backend/app/models/academics.py:81-106`) & `published_eligibility_rules` (`0002_stage6c_public_views_additions.py:19-30`)
- Columns: `rule_id`, `institution_id`, `offering_id` (nullable), `scope_type` (`'offering_specific'` | `'institution_or_level_wide'`), `academic_session`, `applicant_qualification`, `minimum_marks_percent`, `minimum_grade`, `entry_test_name`, `entry_test_minimum`, `entry_test_weight_percent`, `official_wording`, `structured_criteria` (JSONB), `source_url`, `verification_status`, `retrieved_at`.

---

## 2. Frontend Readiness & Architectural Notes

- `frontend/src/types/api.ts` already defines `PublicAdmissionOut`, `PublicEligibilityResponse`, and `PublicEligibilityRuleOut` matching backend schemas.
- `frontend/src/services/publicApi.ts` already implements `listAdmissions(params)` and `getProgramEligibility(programId)`.
- `frontend/src/hooks/usePublicQueries.ts` needs a public `useAdmissionsQuery(params)` hook (for `/admissions` discovery) and `useProgramEligibilityQuery` is already implemented from Stage 14.4.
- **Event-Type Distinction Rule:** Because the backend exposes only `application_open_date`, `application_deadline_date`, and `test_date`, the frontend must **never** infer or label merit-list or fee-submission deadlines from `cycle_name` or `application_deadline_date`. Where merit-list or fee-submission events are referenced in UI, the UI must clearly state that separate merit-list and fee-submission dates are not published in the current API schema.
