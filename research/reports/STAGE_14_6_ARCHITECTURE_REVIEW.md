# Stage 14.6 — Fees & Scholarships Architecture Review

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Scope:** Phase 1 Read-Only Inspection — Fees & Scholarships

---

## 1. Fee Architecture (`FeeSchedule` & `FeeComponent`)

### Verified Backend Structure
- **Models (`backend/app/models/academics.py:130-165`):**
  - `FeeSchedule`: `schedule_id`, `institution_id`, `offering_id` (nullable), `academic_session`, `session_start_year`, `session_end_year`, `is_session_dated`, `applicant_category`, `currency` (`PKR` | `USD`), `billing_basis`, `source_url`, `verification_status`, `retrieved_at`.
  - `FeeComponent`: `component_id`, `schedule_id`, `component_type`, `amount`, `currency`, `is_refundable`.
- **Public Views (`0001_stage6b_production_baseline.py:139-168`, `0002_stage6c_public_views_additions.py:31-41`):**
  - `published_current_fee_schedules`: requires `publication_state = 'published'`, `verification_status = 'official_listed'`, `is_session_dated = TRUE`, `session_end_year >= CURRENT_YEAR`.
  - `published_historical_fee_schedules`: requires `publication_state = 'published'`, `verification_status = 'official_listed'`, and `(is_session_dated = FALSE OR session_end_year < CURRENT_YEAR)`. Emits `fee_freshness_label` = `'undated_uncertain'` (when `is_session_dated = FALSE`) or `'historical'`.
  - `published_fee_components`: joins `fee_schedules` and `published_institutions` under `uniguide_public_ro`.

### Limitations
- No `is_recurring` or charge-frequency field exists on `FeeComponent`.
- No `total_amount` field is stored on `FeeSchedule`; summing components client-side can mix one-time deposits/admission fees with recurring semester/annual tuition.
- No `'estimated'` status exists in the schema.

---

## 2. Scholarship Architecture (`Scholarship`)

### Verified Backend Structure
- **Model (`backend/app/models/academics.py:168-184`):**
  - `Scholarship` table has `scholarship_id`, `institution_id`, `name`, `scholarship_type`, `description`, `coverage_description`, `academic_session`, `application_deadline_date`, `is_ongoing`, `source_url`, `retrieved_at`.
- **Public View (`0003_stage6d2_scholarship_nullable_ongoing.py:21-36`):**
  - `published_scholarships` exposes `scholarship_id`, `institution_id`, `name`, `scholarship_type`, `description`, `coverage_description`, `is_ongoing` (nullable boolean), `availability_status` (`'ongoing'` | `'closed_or_one_time'` | `'unknown'`), `requires_portal_deadline_verification` (`TRUE`), `source_url`, `retrieved_at`.

### Limitations
- **Omitted Columns:** `academic_session` and `application_deadline_date` exist on the `scholarships` table but are **not** projected into `published_scholarships` or `PublicScholarshipOut`.
- No structured `eligibility_criteria` fields, no numeric `award_amount`/`percentage` fields, and no `program_id`/`offering_id` association exist in the public view.

---

## 3. Existing Frontend Usage

- `UniversityProfilePage.tsx` already implements **Fees** and **Scholarships** tabs using `useInstitutionFeesQuery` and `useInstitutionScholarshipsQuery`.
- `/scholarships` is in `MAIN_NAV_ITEMS` (`router.tsx` currently renders `PlaceholderSectionPage`). `/fees` has no route yet.
