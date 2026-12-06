# Stage 9A — Public API & Data Readiness (`STAGE_9A_PUBLIC_API_READINESS.md`)

**Date:** 2026-12-02  
**Test Environment:** Isolated disposable PostgreSQL 16.6 (`uniguide_stage9a_disposable`) + Uvicorn (`127.0.0.1:8099`)  
**Dataset Safety:** `uniguide_test_6b` remained completely untouched (`285` `draft` institutions, `0` published in `published_institutions`)

---

## 1. Endpoint Verification Results (All 11 Groups)

| # | Public Capability | Endpoint Tested | Observed Result | Status |
| --- | --- | --- | --- | --- |
| 1 | University listing, search, filter, pagination | `GET /api/v1/public/universities?q=Alpha&sector=public&page=1&page_size=10` | `total: 1`, `first_slug: "pilot-alpha-university"` | **PASS** |
| 2 | University detail & provenance | `GET /api/v1/public/universities/pilot-alpha-university` | `canonical_name: "Pilot Alpha University"`, `provenance.source_url`, `retrieved_at`, `provenance_status: "verified"` | **PASS** |
| 3 | Campus listing & campus detail | `GET /api/v1/public/universities/{slug}/campuses`, `GET /api/v1/public/campuses/{campus_id}` | `list_count: 1`, `detail_name: "Alpha Main Campus"` | **PASS** |
| 4 | Program listing, search, filter & detail | `GET /api/v1/public/programs?q=Computer&level=undergraduate`, `GET /api/v1/public/programs/{program_id}` | `total: 1`, `detail_title: "BS Computer Science"` | **PASS** |
| 5 | Program offerings | `GET /api/v1/public/offerings?institution_id={inst1}` | `total: 1` | **PASS** |
| 6 | Eligibility rules | `GET /api/v1/public/programs/{program_id}/eligibility` | `status: "verified"`, `rules_count: 1` | **PASS** |
| 7 | Current & historical admissions | `GET /api/v1/public/admissions?scope=current`, `?scope=historical` | `current_total: 1`, `historical_total: 1` | **PASS** |
| 8 | Current & historical fees | `GET /api/v1/public/fees?scope=current&currency=PKR`, `?scope=historical` | `current_total: 1`, `historical_total: 1` | **PASS** |
| 9 | Scholarships & unknown status caveats | `GET /api/v1/public/scholarships?institution_id={inst1}` | `total: 1`, `is_ongoing: null`, caveats `["VERIFY_SCHOLARSHIP_DEADLINE", "SCHOLARSHIP_AVAILABILITY_UNKNOWN"]` | **PASS** |
| 10 | Accreditation filtering | `GET /api/v1/public/accreditations?institution_id={inst2}&authority_acronym=PEC` | `total: 1`, `authority: "PEC"` | **PASS** |
| 11 | University & program comparison | `POST /api/v1/public/compare` | `institutions_compared: 2`, `programs_compared: 2` | **PASS** |

---

## 2. Verdict

**PASS** — All 11 public API endpoint groups pass response validation, pagination, filtering, search, provenance, historical/current separation, and scholarship caveat enforcement.
