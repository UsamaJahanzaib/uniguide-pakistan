# Stage 13 — Frontend Handoff Package (`STAGE_13_FRONTEND_HANDOFF.md`)

**Date:** 2026-12-03  
**Backend Readiness Decision:** **READY WITH CONDITIONS** (Backend API, security, and governance are complete and verified; `uniguide_test_6b` currently has `0` published institutions until human reviewers approve Stage 9D corrections and pilot publication).

---

## 1. Architecture & Stack
- **Framework:** FastAPI `0.115+`, Uvicorn, SQLAlchemy `2.0+`, Alembic `1.13+`, Pydantic `v2`, `structlog`.
- **Datastores:** PostgreSQL `16.6` (`uniguide_app` runtime role + `uniguide_public_ro` view-only role), Redis `>= 5.0` (distributed sliding-window rate limiting).
- **Base API URL:** `http://127.0.0.1:8000/api/v1` (local) — configurable via frontend `NEXT_PUBLIC_API_BASE_URL` / `VITE_API_BASE_URL`.

## 2. Endpoint Inventory & Examples
- Full `27`-operation inventory: [STAGE_12_API_ENDPOINT_INVENTORY.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_12_API_ENDPOINT_INVENTORY.json)
- Real JSON request/response examples: [STAGE_13_API_EXAMPLES.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_13_API_EXAMPLES.json)

## 3. Authentication, Roles & Workflow
- **Auth Flow:** `POST /api/v1/auth/login` (returns `15`-min `access_token` + `7`-day `refresh_token`; `totp_code` required when `mfa_enabled=true`), `POST /api/v1/auth/refresh` (rotating refresh token; reuse revokes session `401`), `POST /api/v1/auth/logout`, `GET /api/v1/auth/me`.
- **Roles:** `researcher` (create/submit), `reviewer` (approve/reject/publish/archive; cannot self-approve), `admin` (all + `/admin/jobs`).
- **Admin Workflow:** `POST /api/v1/admin/institutions`, `/workflow/{entity_type}/{entity_id}/{submit,approve,publish,reject,archive}`, and `/revisions/{entity_type}/{entity_id}` + `/revisions/{revision_id}/{approve,publish,reject}`.

## 4. Pagination, Search, Comparison & Error Contracts
- **Pagination:** `{items, total, page, page_size, total_pages}`.
- **Error Envelope:** `{"error": {"code", "message", "request_id", "details"}}` (`401`, `403`, `404`, `409`, `413`, `422`, `423`, `429` + `Retry-After`, `500`, `503`).
- **Provenance & Caveats:** Every factual model carries `provenance` (`source_url`, `retrieved_at`, `provenance_status`) and `caveats`.
- **Search & Compare:** `GET /public/universities`, `GET /public/programs`, `POST /public/compare`.

## 5. Local Setup, Env Vars & Synthetic Seed Accounts
- **Env Template:** [backend/.env.example](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/.env.example) (`APP_ENV`, `DATABASE_URL`, `JWT_SECRET_KEY`, `CORS_ALLOWED_ORIGINS`, `TRUSTED_PROXIES`, `RATE_LIMIT_STORAGE_URL`, `ENABLE_API_DOCS`).
- **OpenAPI Docs:** Available at `/docs`, `/redoc`, `/openapi.json` in `APP_ENV=development` (disabled `404` in `production` by default).
- **Synthetic Test Accounts:** Provision synthetic `researcher` / `reviewer` rows in a disposable local dev DB only (never against `uniguide_test_6b` or production).
- **Known Limitations & Rules:** Frontend must **never** bypass backend publication rules or access PostgreSQL directly; `uniguide_test_6b` currently exposes `0` public rows until human-approved Stage 9D corrections and pilot publication are executed.
