# Stage 14.6 — Fees & Scholarships API Contract Review

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Backend Sources:** `backend/app/api/v1/public.py`, `backend/app/repositories/public.py`, `backend/app/schemas/public.py`

---

## 1. Fees Contract (`GET /api/v1/public/fees`)

- **Supported Query Parameters:**
  - `scope`: `'current' | 'historical' | 'all'` (default `'current'`)
  - `institution_id`: `UUID | null`
  - `offering_id`: `UUID | null`
  - `currency`: `'PKR' | 'USD' | null`
  - `page`: `int >= 1`, `page_size`: `int` (`1..100`)
- **Sorting:** Fixed `ORDER BY session_end_year DESC NULLS LAST` (no `sort` query param).
- **Unsupported Filters:** `q`, `program_id`, `province`, `city`, `level`, `billing_basis`, `applicant_category`.
- **Response (`PaginatedResponse<PublicFeeScheduleOut>`):**
  - `schedule_id`, `institution_id`, `offering_id` (nullable), `academic_session` (nullable), `session_start_year` (nullable), `session_end_year` (nullable), `applicant_category` (nullable), `currency`, `billing_basis`, `is_current`, `fee_freshness_label` (`'current'` | `'historical'` | `'undated_uncertain'`), `components: PublicFeeComponentOut[]` (`component_id`, `component_type`, `amount`, `currency`, `is_refundable`), `provenance`, `caveats` (`HISTORICAL_OR_UNDATED_FEE` warning when `!is_current`).
- **Governance Rules:**
  - Institution-level vs. offering-level fees are distinguished only via `offering_id !== null`.
  - Do **not** compute or display a "Total Fee" sum across `components`, because one-time vs. recurring frequency is not modeled per component.

---

## 2. Scholarships Contract (`GET /api/v1/public/scholarships`)

- **Supported Query Parameters:**
  - `institution_id`: `UUID | null`
  - `scholarship_type`: `str | null` (exact match)
  - `page`: `int >= 1`, `page_size`: `int` (`1..100`)
- **Sorting:** Fixed `ORDER BY name ASC`.
- **Unsupported Filters:** `q`, `availability_status`, `is_ongoing`, `province`, `city`, `program_id`.
- **Response (`PaginatedResponse<PublicScholarshipOut>`):**
  - `scholarship_id`, `institution_id`, `name`, `scholarship_type`, `description` (nullable), `coverage_description` (nullable), `is_ongoing` (nullable `boolean`), `availability_status` (`'ongoing' | 'closed_or_one_time' | 'unknown'`), `requires_portal_deadline_verification` (`boolean`), `provenance`, `caveats` (`VERIFY_SCHOLARSHIP_DEADLINE`, plus `SCHOLARSHIP_AVAILABILITY_UNKNOWN` when `is_ongoing === null`).
- **Governance Rules:**
  - Never infer that a scholarship is currently accepting applications when `availability_status` is `'unknown'` or because `requires_portal_deadline_verification` is `true`.

---

## 3. Proposed Future Backend Enhancements (Not Implemented)

1. Add component recurrence (`charge_frequency`: `'one_time' | 'per_semester' | 'annual'`) or backend-verified totals on `PublicFeeScheduleOut`.
2. Project `academic_session` and `application_deadline_date` into `published_scholarships` / `PublicScholarshipOut`, plus optional `q` and `availability_status` filters on `/public/scholarships` and `q`/`program_id` on `/public/fees`.
