# Stage 15.3 — Preview API Implementation (`STAGE_15_3_PREVIEW_API_IMPLEMENTATION.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.3 Phase 2B — Isolated Preview API  
**Date:** 2026-12-05  

---

## 1. Files Created / Modified

| File | Change |
| :--- | :--- |
| [config.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/config.py#L48-L110) | Added `enable_preview_mode: bool = False` and `preview_database_url: str | None = None`; added production fail-closed validator rejecting both when `APP_ENV=production`. |
| [session.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/db/session.py#L43-L68) | Added `get_preview_engine()`, `get_preview_session_factory()`, and `get_preview_db()` enforcing `SET LOCAL ROLE uniguide_public_ro;` and `rollback()` + `close()`. |
| [public.py (repository)](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/repositories/public.py#L57-L68) | Parameterized `PublicRepository(db, view_prefix="published_" | "preview_")` with `ALLOWED_VIEW_PREFIXES` allowlist so all queries, caveats, provenance, and pagination logic are shared with zero duplication. |
| [public.py (router)](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/api/v1/public.py#L41-L234) | Extracted `build_public_router(...)` factory used by both `/public` and `/preview`. |
| [preview.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/api/v1/preview.py) | Created `/preview` router bound to `get_preview_db` and `view_prefix="preview_"`. |
| [main.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/main.py#L64-L78) | Conditionally mounts `preview.router` under `/api/v1` only when `enable_preview_mode=True`, `app_env != "production"`, and `preview_database_url` is set. |
| [test_stage15_3_preview.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/tests/test_stage15_3_preview.py) | Added unit/integration tests for disabled-by-default `404`, production `ValueError`, full dataset counts, all 7 province filters, 4-way compare, `/public/*` isolation, and read-only enforcement. |

---

## 2. Implemented Preview Endpoints (`/api/v1/preview/*`)

- `GET /api/v1/preview/universities`
- `GET /api/v1/preview/universities/{slug}`
- `GET /api/v1/preview/universities/{slug}/campuses`
- `GET /api/v1/preview/campuses/{campus_id}`
- `GET /api/v1/preview/programs`
- `GET /api/v1/preview/programs/{program_id}`
- `GET /api/v1/preview/offerings`
- `GET /api/v1/preview/programs/{program_id}/eligibility`
- `GET /api/v1/preview/admissions`
- `GET /api/v1/preview/fees`
- `GET /api/v1/preview/scholarships`
- `GET /api/v1/preview/accreditations`
- `POST /api/v1/preview/compare`
