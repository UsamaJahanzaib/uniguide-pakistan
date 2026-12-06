# Stage 14.4 — API Contract Review

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Backend Sources:** `backend/app/api/v1/public.py`, `backend/app/repositories/public.py`, `backend/app/schemas/public.py`

---

## 1. Program & Related Endpoints

| Endpoint | Supported Query / Path Params | Response Schema | Contract Notes |
| :--- | :--- | :--- | :--- |
| `GET /api/v1/public/programs` | `q` (`official_title ILIKE`), `institution_id`, `campus_id`, `level`, `mode`, `discipline_broad`, `page` (`>=1`), `page_size` (`1..100`) | `PaginatedResponse<PublicProgramSummary>` | **Does NOT support** `province` or `city` filters; **does NOT include** `university_name` or `campus_name` on `PublicProgramSummary` |
| `GET /api/v1/public/programs/{program_id}` | `program_id: UUID` | `PublicProgramDetail` | Extends `PublicProgramSummary` with `offerings: PublicOfferingOut[]` and `accreditations: PublicAccreditationOut[]` (404 `NOT_FOUND` if unpublished/missing) |
| `GET /api/v1/public/programs/{program_id}/eligibility` | `program_id: UUID` | `PublicEligibilityResponse` | Returns `eligibility_status: 'verified' | 'unverified'`, `rules: PublicEligibilityRuleOut[]`, `caveats` (`ELIGIBILITY_UNVERIFIED` warning if empty) |
| `GET /api/v1/public/offerings` | `program_id`, `institution_id`, `campus_id`, `page`, `page_size` | `PaginatedResponse<PublicOfferingOut>` | Nullable `campus_id`, `raw_campus_name`, `study_shift`; `is_campus_unresolved` emits `UNRESOLVED_CAMPUS` caveat |
| `GET /api/v1/public/campuses/{campus_id}` | `campus_id: UUID` | `PublicCampusOut` | Used to resolve verified campus name/location when `offering.campus_id` is non-null |
| `GET /api/v1/public/universities` | `q`, `sector`, `province`, `city`, `institution_type`, `sort`, `page`, `page_size` | `PaginatedResponse<PublicUniversitySummary>` | Can populate university filter options and map `institution_id` -> `canonical_name` & `slug` |
| `GET /api/v1/public/accreditations` | `institution_id`, `authority_acronym`, `tier`, `page`, `page_size` | `PaginatedResponse<PublicAccreditationOut>` | `valid_from_date`, `valid_to_date`, `batch_from`, `batch_to`, `session_start`, `session_end` are nullable; undated/historical/conditional caveats included |

---

## 2. Nullable Fields & Governance Implications for UI

1. **`PublicProgramSummary`:**
   - `award_title`, `discipline_broad`, `discipline_specific`, `duration_years`, `credit_hours` are all nullable (`| null`).
   - `q` searches `p.official_title ILIKE :q`.
   - Since `university_name` is not on `PublicProgramSummary`, the frontend can display a resolved university link when `institution_id` is present in the fetched `GET /public/universities` list, and otherwise avoid fabricating a name.
   - Because `GET /public/programs` does not support `province` or `city` parameters, `/programs` must **not** render fake province/city filters.
2. **`PublicEligibilityRuleOut`:**
   - `offering_id`, `academic_session`, `applicant_qualification`, `minimum_marks_percent`, `minimum_grade`, `entry_test_name`, `entry_test_minimum`, `entry_test_weight_percent`, `official_wording`, `structured_criteria` are all nullable.
   - When `eligibility_status === 'unverified'`, display the backend's `ELIGIBILITY_UNVERIFIED` caveat and never infer or calculate eligibility.
3. **`PublicAccreditationOut`:**
   - `publication_accreditation_tier` distinguishes `accredited_current`, `accredited_undated_caution`, `accredited_historical_bound_warning`, `conditional_or_in_process`, and `listed_non_accredited`.
   - Undated records (`ACCREDITATION_UNDATED`) must never be presented as currently valid.
