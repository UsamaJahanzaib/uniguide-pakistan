# Stage 12 — Frontend Integration Contract (`STAGE_12_FRONTEND_INTEGRATION_CONTRACT.md`)

**Date:** 2026-12-03  
**Base URL:** `/api/v1`  
**Examples:** [STAGE_13_API_EXAMPLES.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_13_API_EXAMPLES.json)

---

## 1. Public Read Contract (No Auth Required)

- `GET /api/v1/public/universities` (`q`, `sector`, `province`, `city`, `institution_type`, `sort`, `page`, `page_size`)
- `GET /api/v1/public/universities/{slug}`
- `GET /api/v1/public/universities/{slug}/campuses` (`recognized_only`)
- `GET /api/v1/public/campuses/{campus_id}`
- `GET /api/v1/public/programs` (`q`, `institution_id`, `campus_id`, `level`, `mode`, `discipline_broad`, `page`, `page_size`)
- `GET /api/v1/public/programs/{program_id}` & `/eligibility`
- `GET /api/v1/public/offerings`, `/admissions?scope=current|historical|all`, `/fees?scope=current|historical|all`, `/scholarships`, `/accreditations`
- `POST /api/v1/public/compare` (`{institution_ids: UUID[], program_ids: UUID[]}`)

## 2. Mandatory UI Rendering Rules

1. Always render `caveats` (e.g., `VERIFY_SCHOLARSHIP_DEADLINE`, `SCHOLARSHIP_AVAILABILITY_UNKNOWN`, `ELIGIBILITY_UNVERIFIED`, `NO_CURRENT_OPEN_ADMISSIONS`) visibly.
2. Never display `is_ongoing: null` scholarships as "Open" or "Ongoing".
3. Never merge `scope=historical` admissions/fees into `scope=current` views.
4. Never imply university HEC recognition equals program-level professional accreditation.
5. Handle `429` (`Retry-After`) and `503` (`RATE_LIMIT_BACKEND_UNAVAILABLE`) gracefully.
