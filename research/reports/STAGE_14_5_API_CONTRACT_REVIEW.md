# Stage 14.5 — API Contract Review

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Backend Sources:** `backend/app/api/v1/public.py`, `backend/app/repositories/public.py`, `backend/app/schemas/public.py`

---

## 1. Admissions Endpoint (`GET /api/v1/public/admissions`)

- **Supported Query Parameters:**
  - `scope`: `'current' | 'historical' | 'all'` (default `'current'`)
  - `institution_id`: `UUID | null`
  - `page`: `int >= 1`
  - `page_size`: `int` (`1..100`)
- **Unsupported Filters (Must NOT Be Faked):**
  - `q` (free-text search), `program_id`, `province`, `city`, `level`, `academic_session`, and `effective_admission_state` are **not** supported by `GET /api/v1/public/admissions`.
- **Response (`PaginatedResponse<PublicAdmissionOut>`):**
  - `cycle_id`, `institution_id`, `offering_id` (nullable), `academic_session` (nullable), `cycle_name`, `application_open_date` (nullable), `application_deadline_date` (nullable), `test_date` (nullable), `source_admission_status`, `effective_admission_state`, `is_current`, `provenance`, `caveats`.
- **Relationship Note:** `PublicAdmissionOut` provides `institution_id` and nullable `offering_id`, **not** `university_name`, `program_id`, or `program_title`. University names can be resolved via `GET /public/universities?page_size=100`; offering/program links require `offering_id` when non-null.

---

## 2. Eligibility Endpoint (`GET /api/v1/public/programs/{program_id}/eligibility`)

- **Supported Parameters:** `program_id: UUID` (path). There is no standalone `/public/eligibility` listing endpoint.
- **Response (`PublicEligibilityResponse`):**
  - `program_id`, `eligibility_status` (`'verified' | 'unverified'`), `rules: PublicEligibilityRuleOut[]`, `caveats` (`ELIGIBILITY_UNVERIFIED` warning when `rules` is empty).
  - Returns `404 NOT_FOUND` if the program is not published.
- **Rule Fields (`PublicEligibilityRuleOut`):**
  - `scope_type`, `academic_session`, `applicant_qualification`, `minimum_marks_percent`, `minimum_grade`, `entry_test_name`, `entry_test_minimum`, `entry_test_weight_percent`, `official_wording`, `structured_criteria` (JSONB dict), `provenance`.
  - Note: `structured_criteria` may contain required subjects or extra structured conditions when populated, and must be rendered safely as read-only key/value data without inventing missing fields.

---

## 3. Readiness for Phase 2+

Phase 1 inspection is complete. Stopping for human review before implementing `/admissions` (Phase 2–6).
