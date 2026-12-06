# Stage 17.4.1 — API Isolation Audit

**Files Audited:** [career_guidance.py (API)](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/api/v1/career_guidance.py), [career_guidance.py (Repo)](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/repositories/career_guidance.py), [public.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/api/v1/public.py), [preview.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/api/v1/preview.py), [session.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/db/session.py), [rate_limit.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/rate_limit.py)

---

## 1. Public vs Preview View & Role Isolation
- `/api/v1/public/career-guidance/*` binds strictly to `get_public_db` (`SET LOCAL ROLE uniguide_public_ro`) and queries `published_*` views (`ALLOWED_VIEW_PREFIXES`).
- `/api/v1/preview/career-guidance/*` binds strictly to `get_preview_db` (`SET LOCAL ROLE uniguide_public_ro` against `PREVIEW_DATABASE_URL`), queries `preview_*` views, is rejected in `APP_ENV="production"`, and returns `is_preview_data: true`, `data_visibility_scope: "preview"`, and `DEVELOPMENT PREVIEW DATA` notice.
- **Provenance & Schemas:** Responses expose Pydantic DTOs only (`GuidanceEvaluateResponse`, `GuidanceRecommendationResponse`) with `ProvenanceRef` (`source_url`, `retrieved_at`, `provenance_status`).
- **Rate Limiting:** `/api/v1/public/career-guidance/*` matches `path.startswith("/api/v1/public")` -> `public_read` bucket in `classify_request_rule`.

---

## 2. Active Database Exposure Risk (External to API Code)
While the API router isolation itself is sound, the **underlying `uniguide_test_6b` database** currently contains `4` synthetic `published` test institutions left by `tests/conftest.py`. As a result, `http://127.0.0.1:8000/api/v1/public/universities` currently serves those 4 synthetic test rows until `uniguide_test_6b` is restored.
