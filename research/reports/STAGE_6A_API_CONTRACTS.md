# Stage 6A — Core API Contracts (Specification Only)

**Base Prefix:** `/api/v1`  
**Standard Pagination:** `?page=1&page_size=20` (max `100`) → `{ "items": [...], "total": int, "page": int, "page_size": int, "total_pages": int }`  
**Standard Error Format:** `{ "error": { "code": "NOT_FOUND|VALIDATION_ERROR|FORBIDDEN|RATE_LIMITED", "message": "...", "request_id": "..." } }`

---

## 1. Public Read-Only Endpoints (Backed Strictly by `published_*` Views)

| Endpoint | Query Filters & Sorting | Response Contract Highlights |
| :--- | :--- | :--- |
| `GET /public/universities` | `q`, `sector` (`public\|private`), `province`, `city`, `institution_type`, `sort` (`canonical_name\|city`); default excludes `suspended` & `needs_review` | Returns `institution_id`, `canonical_name`, `slug`, `sector`, `institution_type`, `has_classification_caveat`, `province_territory`, `city`, `official_website_url`, `source_url`, `retrieved_at`. |
| `GET /public/universities/{slug}` | Path: `slug` | Full profile + `recognition_caveats[]`, `campuses_summary`, `program_counts_by_level`, `latest_verified_at`. Returns `404` for suppressed/suspended in public search (or explicit warning payload on `/public/warnings/institutions/{slug}`). |
| `GET /public/universities/{slug}/campuses` | `recognized_only=true\|false` | Returns `published_campuses` with `publication_campus_label` (`verified_hec_recognized_campus` vs `documented_main_campus_parent_hec_listed`). |
| `GET /public/programs` | `q`, `institution_id`, `campus_id`, `level`, `mode`, `discipline_broad`, `accreditation_tier`, `sort` (`official_title\|tuition`) | Returns canonical `published_programs` with offering campuses (`campus_id` nullable when `is_campus_unresolved=true`) and `publication_accreditation_tier` warnings. |
| `GET /public/programs/{program_id}` | Path: `program_id` | Program detail + `offerings[]` (each with `campus_resolution_status`, `raw_campus_name`), `accreditations[]` (with `publication_accreditation_tier` & validity bounds), `qualifications_hec_level7_8[]`. |
| `GET /public/programs/{program_id}/eligibility` | `academic_session` | Returns `offering_specific` rules first, falling back to `institution_or_level_wide` rules; returns explicit `{ "eligibility_status": "unverified", "reason": "..." }` for P20 MUET / missing rules. |
| `GET /public/admissions` | `institution_id`, `state` (`currently_open\|upcoming\|closed`), `session` | Evaluates `effective_admission_state` against `CURRENT_DATE`; excludes `stale_open_claim` & `unknown_undated` when `state=currently_open`. |
| `GET /public/fees` | `institution_id`, `offering_id`, `current_only=true\|false`, `currency` (`PKR\|USD`) | Returns `fee_schedules` + nested `fee_components[]` + `is_current_or_recent_session` flag and `academic_session`. |
| `GET /public/scholarships` | `institution_id`, `scholarship_type` | Returns `published_scholarships` with `requires_portal_deadline_verification: true` caveat. |
| `POST /public/compare` | Body: `{ "institution_ids": [uuid, ...], "program_ids": [uuid, ...] }` (max 4 items) | Side-by-side matrix preserving independent `recognition`, `accreditation_tier`, `admission_state`, and `fee_session` per item without synthetic "winner" scores. |

## 2. Administrative Verification & Approval Endpoints (RBAC Protected)

| Endpoint | Allowed Roles | Behavior |
| :--- | :--- | :--- |
| `GET /admin/review-queue` | `researcher`, `reviewer`, `admin` | Lists `needs_review`, `classification_pending`, `unresolved_campus`, and `stale_open_claim` items. |
| `POST /admin/submissions` | `researcher`, `admin` | Submits proposed update with mandatory `source_url`, `retrieved_at`, and `reason` into `pending_review` state (never auto-published). |
| `POST /admin/approvals/{entity_type}/{entity_id}` | `reviewer`, `admin` | Approves or rejects a `pending_review` change; atomically updates target row, writes `fact_verifications` + `change_log` + `audit_events`. |
| `POST /admin/suppress/{entity_type}/{entity_id}` | `reviewer`, `admin` | Immediately sets `suspended`/`needs_review` with mandatory regulator `source_url` and `reason`, removing entity from `published_*` views. |
