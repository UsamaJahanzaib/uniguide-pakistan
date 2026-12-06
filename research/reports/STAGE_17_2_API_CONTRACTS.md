# Stage 17.2 — Backend API Contracts (`STAGE_17_2_API_CONTRACTS.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17.2 Part D — Proposed Read-Only Career Guidance API (Design Only)  
**Date:** 2026-12-05  

---

## 1. Endpoint Architecture & Separation Decision

Recommend **separate** metadata lookup endpoints (`GET`) + a **single combined evaluation & recommendation endpoint** (`POST /recommendations`, with optional `evaluate` mode) rather than two stateful round-trips, because:
1. Evaluating eligibility and generating top-3 recommendations share the exact same candidate query and avoids persisting student profiles server-side.
2. Keeping `evaluate` as a lightweight dry-run or single-program check (`POST /evaluate`) remains optional for Phase 2 if per-program checking from `/programs/:id` is desired.

All public endpoints run under `get_public_db()` (`uniguide_public_ro`, `published_*` views), with `/api/v1/preview/career-guidance/*` equivalents available only in dev preview mode.

---

## 2. Proposed Endpoints

| Method & Path | Purpose | Rate Limit | Auth |
| :--- | :--- | :---: | :--- |
| `GET /api/v1/public/career-guidance/qualifications` | Return supported applicant qualification taxonomy & subject groups | `120/60` | None (Public) |
| `GET /api/v1/public/career-guidance/degrees` | Return available `programs` titles & `discipline_broad` options (`q`, `level`, `page`, `page_size`) | `120/60` | None (Public) |
| `POST /api/v1/public/career-guidance/recommendations` | Evaluate `StudentGuidanceProfile` and return `0–3` explained recommendations | `30/60` | None (Public) |

### 2.1 `POST /api/v1/public/career-guidance/recommendations`

- **Request Validation (Pydantic v2):**
  - `qualification`: enum (`fsc_pre_eng`, `fsc_pre_med`, `ics`, `fa`, `icom`, `a_level`, `dae`, `hssc_other`, `matric`, `other`)
  - `result_status`: `completed` | `awaiting_results` | `expected_marks`
  - `obtained_marks` (`>= 0`), `total_marks` (`> 0`), cross-field check `obtained_marks <= total_marks` (`422` on violation)
  - `preferred_degree_query` (max `120` chars), `preferred_sector` (`public` | `private` | `None`), `preferred_province` (canonical enum), `willing_to_relocate` (`bool`)
- **Response Contract (`GuidanceRecommendationResponse`):**
  - `algorithm_version`: `"1.0.0"`
  - `data_visibility_scope`: `"published"` | `"preview"`
  - `calculated_percentage`: `float`
  - `recommendations`: list of `0..3` `GuidanceRecommendationItem` (`institution_id`, `campus_id`, `program_id`, `offering_id`, `eligibility_status`, `eligibility_reasons`, `unmet_requirements`, `unknown_requirements`, `subject_compatibility`, `preference_matches`, `preference_mismatches`, `recommendation_score`, `recommendation_reasons`, `evidence_confidence`, `data_freshness`, `admission_status`, `caveats`, `provenance`)
  - `insufficient_data_notice`: `string | null`
- **Errors:** `422` invalid marks/enums, `429` rate limit exceeded, `503` DB unavailable.
