# Stage 15.3 — Architecture Assessment (`STAGE_15_3_ARCHITECTURE_ASSESSMENT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.3 Phase 1 — Preview Mode Architecture Assessment  
**Date:** 2026-12-05  

---

## 1. Verified Source Baseline (`uniguide_test_6b`)

- **Database:** `uniguide_test_6b` (`127.0.0.1:55432`, PostgreSQL 16.6, Alembic `0005_stage9b_app_role`)
- **Tables / Rows:** `24` tables, `30,486` total rows (`285` `draft` institutions, `500` campuses, `2,621` programs, `3,152` offerings, `182` eligibility rules, `10,788` program accreditations, `61` admission cycles, `793` fee schedules, `2,562` fee components, `226` scholarships, `500` recognition records, `1,605` sources, `285` fact verifications, `14` inactive users, `68` audit events).
- **Public Views:** All `12` `published_*` views return `0` rows because `publication_state = 'published'` is enforced on all root and child entities.

---

## 2. Selected Isolated Preview Architecture

### 2.1 Isolated Preview Database (`uniguide_preview_dev`)
- **Creation Method:** Snapshot `uniguide_test_6b` via `pg_dump` and restore into a separate PostgreSQL database `uniguide_preview_dev` on the same local instance (`127.0.0.1:55432`).
- **Why Isolated DB Snapshot:** Guarantees zero mutations, zero schema additions, and zero privilege escalations on `uniguide_test_6b`. Preserves all primary keys, foreign keys, `publication_state = 'draft'`, `verification_status`, `operational_status`, `hec_recognition_status`, `source_url`, and `retrieved_at` values verbatim.
- **Preview Views (`preview_*`):** Created exclusively inside `uniguide_preview_dev` (mirroring the exact column contracts of the `12` `published_*` views, but reading draft/unverified/historical/incomplete records honestly without mutating `publication_state` to `'published'`). Read-only `SELECT` on `preview_*` views is granted to `uniguide_public_ro`.

### 2.2 Isolated Preview API (`/api/v1/preview/*`)
- **Configuration & Fail-Closed Guards:**
  - `ENABLE_PREVIEW_MODE: bool = False` (disabled by default) and `PREVIEW_DATABASE_URL: str | None = None`.
  - `Settings.validate_production_security()` rejects startup if `APP_ENV=production` and either `ENABLE_PREVIEW_MODE=true` or `PREVIEW_DATABASE_URL` is set.
  - `create_app()` mounts `/api/v1/preview/*` **only** when `enable_preview_mode=True`, `app_env != 'production'`, and `preview_database_url` is configured. Otherwise `/api/v1/preview/*` is unmounted (`404`).
- **Repository Reuse:** Parameterize `PublicRepository(db, view_prefix="published_" | "preview_")` (strictly allowlisted) so `/api/v1/public/*` always queries `published_*` on `DATABASE_URL` under `uniguide_public_ro`, while `/api/v1/preview/*` queries `preview_*` on `PREVIEW_DATABASE_URL` under `uniguide_public_ro`.

### 2.3 Frontend Integration (`VITE_ENABLE_PREVIEW_MODE`)
- `frontend/src/constants/env.ts` adds `VITE_ENABLE_PREVIEW_MODE` (`ENABLE_PREVIEW_MODE: boolean`, rejected in production builds/configs).
- `frontend/src/services/publicApi.ts` switches `/public/*` -> `/preview/*` when `ENV.ENABLE_PREVIEW_MODE` is `true`, reusing 100% of existing React pages, query hooks, Zod schemas, and components.
- `frontend/src/layouts/MainLayout.tsx` renders the persistent development preview banner on every route when `ENV.ENABLE_PREVIEW_MODE` is `true`.
