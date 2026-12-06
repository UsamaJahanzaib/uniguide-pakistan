# Stage 14.7 — University Comparison API Contract Review

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Backend Sources:** `backend/app/api/v1/public.py`, `backend/app/schemas/public.py`, `backend/app/core/config.py`

---

## 1. Primary Comparison Endpoint (`POST /api/v1/public/compare`)

- **Request Schema (`CompareRequest`, `schemas/public.py:196-198`):**
  - `institution_ids: list[UUID]` (`max_length=4`, default `[]`)
  - `program_ids: list[UUID]` (`max_length=4`, default `[]`)
- **Rate Limit (`config.py:81`):** `30/60` (30 requests per 60 seconds).
- **Response Schema (`CompareResponse`, `schemas/public.py:201-215`):**
  - `institutions: ComparedInstitutionItem[]`:
    - `institution: PublicUniversityDetail` (includes `campuses: PublicCampusOut[]`, `program_counts_by_level`, `chartered_by`, `operational_status`, `verification_status`, `provenance`, `caveats`)
    - `current_open_admissions_count: int`
    - `current_fee_schedules_count: int`
    - `caveats: CaveatItem[]` (adds `NO_CURRENT_OPEN_ADMISSIONS` info caveat if `current_open_admissions_count === 0`)
  - `programs: ComparedProgramItem[]`:
    - `program: PublicProgramDetail` (includes `offerings: PublicOfferingOut[]`, `accreditations: PublicAccreditationOut[]`, `provenance`, `caveats`)
    - `caveats: CaveatItem[]`
- **All-or-Nothing 404 Behavior (`public.py:200-223`):**
  - If **any** requested `institution_id` or `program_id` is unpublished or missing, `POST /public/compare` raises `404 NOT_FOUND` for the entire request (no partial success response).

---

## 2. Supporting Public Endpoints (Per-Institution Enrichment)

All read endpoints share `rate_limit_public_read = "120/60"` (`config.py:80`):
- `GET /api/v1/public/universities` (`q`, `sector`, `province`, `city`, `institution_type`, `sort`, `page`, `page_size`) — powers the university selector.
- `GET /api/v1/public/admissions?scope=all&institution_id={id}` — provides detailed cycle states (`currently_open`, `upcoming`, `closed`, `stale_open_claim`, `unknown_undated`, `not_announced_or_stale`).
- `GET /api/v1/public/fees?scope=all&institution_id={id}` — provides itemized fee schedules (`currency`, `is_current`, `fee_freshness_label`, `components`).
- `GET /api/v1/public/scholarships?institution_id={id}` — provides `availability_status`, `scholarship_type`, and caveats.
- `GET /api/v1/public/accreditations?institution_id={id}` — provides council accreditations (`authority_acronym`, `publication_accreditation_tier`, validity dates).
- `GET /api/v1/public/programs/{program_id}/eligibility` — provides program-level eligibility rules.

---

## 3. Contract Limitations & Proposed Backend Enhancements

1. **Batch 404 on Single Missing ID:** `POST /public/compare` fails the whole request with `404` if one ID is invalid/unpublished. Frontend must handle `404` gracefully (e.g., prompt user to clear invalid IDs) or validate selections via `GET /public/universities`.
2. **Summary-Only Admissions/Fees on `ComparedInstitutionItem`:** `POST /public/compare` returns counts (`current_open_admissions_count`, `current_fee_schedules_count`) rather than nested schedules/cycles. A future backend enhancement could optionally embed top-level fee currency/session summaries or support batch `institution_ids` filtering on `/public/admissions`, `/public/fees`, `/public/scholarships`, and `/public/accreditations`.
3. **Eligibility Not Included in `ComparedProgramItem`:** Comparing eligibility across programs requires separate `GET /public/programs/{id}/eligibility` calls unless added to `ComparedProgramItem` in a future backend stage.
