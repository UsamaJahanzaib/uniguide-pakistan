# Production Readiness Audit — Application Inventory

**Audit Date:** 2026-12-06  
**Scope:** Full-stack repository inventory (`backend/`, `frontend/`, `backend/tests/`) — strictly read-only inspection.

---

## 1. Backend Architecture (`backend/app/`)

### 1.1 Entrypoint & Middleware (`backend/app/main.py`)
- **Framework:** FastAPI (`create_app()`).
- **Middleware & Guards:**
  - `enforce_max_request_size`: enforces `cfg.max_request_bytes` (`1,048,576` bytes default, returns HTTP `413 REQUEST_TOO_LARGE`).
  - `attach_request_id`: propagates or generates `X-Request-ID` on every request/response.
  - `CORSMiddleware`: configured via `cfg.cors_allowed_origins` (rejects `'*'` when credentials enabled).
  - Rate limiting (`register_rate_limiter`): Redis-backed sliding/window limiter (`RATE_LIMIT_STORAGE_URL` mandatory when `APP_ENV=production`).
  - OpenAPI/Swagger docs (`/docs`, `/redoc`, `/openapi.json`): automatically disabled when `APP_ENV=production` unless `enable_api_docs=True`.

### 1.2 API Routers (`backend/app/api/v1/`)
| Router File | Prefix / Responsibility | Status |
|---|---|---|
| `health.py` | `/api/v1/health`, readiness probes | Implemented |
| `auth.py` | `/api/v1/auth/*` (JWT login, refresh, MFA, lockout) | Implemented |
| `public.py` | `/api/v1/public/*` (`published_*` read-only views) | Implemented |
| `preview.py` | `/api/v1/preview/*` (`preview_*` views, non-prod only) | Implemented |
| `career_guidance.py` | `/career-guidance/*` (qualifications, degrees, validate, evaluate, recommend) | Implemented |
| `admin_publication.py` | `/api/v1/admin/workflow/{entity_type}/{entity_id}/submit\|approve\|publish\|reject\|archive`, `/admin/jobs`, `/admin/institutions` | Implemented (backend only) |

### 1.3 Domain Services (`backend/app/services/`)
- `publication.py` (`PublicationService`): Enforces `ALLOWED_TRANSITIONS` (`draft -> submitted -> approved -> published`), two-person approval rule (`submitted_by == actor.user_id` -> `403 TWO_PERSON_VIOLATION`), `approved_by`/`approved_at` gate before publish, and `AuditRepository.log_change`.
- `program_matcher.py`: Canonical program title normalization, alias expansion, level gating, and unrelated-discipline rejection.
- `eligibility_evaluator.py` (`EligibilityEvaluator`): Deterministic 10-dimension rule evaluator (`SATISFIED`, `NOT_SATISFIED`, `UNKNOWN`, `NOT_APPLICABLE`, `CONDITIONAL`) producing `ELIGIBLE`, `CONDITIONALLY_ELIGIBLE`, `INSUFFICIENT_INFORMATION`, or `INELIGIBLE`.
- `recommendation_service.py` (`RecommendationService`, `ALGORITHM_VERSION = "1.1.0"`, `SCORING_VERSION = "1.0.0"`): Ranks up to 3 recommendations with explicit weights (`eligibility_tier: 0.35`, `program_match: 0.25`, `location_match: 0.20`, `sector_match: 0.10`, `admission_freshness: 0.10`).
- `auth.py` & `jobs.py`: Authentication/session management and background job status tracking.

### 1.4 Automated Backend Tests (`backend/tests/`)
- `test_stage10_11_unit.py`
- `test_stage15_3_preview.py`
- `test_stage17_4_career_guidance.py`
- `test_stage17_4_3_matching_regression.py`
- `test_stage17_4_4_broad_validation.py`
- `test_stage17_4_5_defect_fixes.py`
- `test_stage17_6_evaluator_safety.py`

---

## 2. Frontend Architecture (`frontend/src/`)

### 2.1 Routes (`frontend/src/routes/router.tsx`)
| Route | Page Component | Status |
|---|---|---|
| `/` | `HomePage.tsx` | Implemented |
| `/universities` | `UniversitiesPage.tsx` | Implemented |
| `/universities/:slug` | `UniversityProfilePage.tsx` | Implemented |
| `/programs` | `ProgramsPage.tsx` | Implemented |
| `/programs/:programId` | `ProgramDetailPage.tsx` | Implemented |
| `/compare` | `ComparePage.tsx` | Implemented |
| `/admissions` | `AdmissionsPage.tsx` | Implemented |
| `/fees` | `FeesPage.tsx` | Implemented |
| `/scholarships` | `ScholarshipsPage.tsx` | Implemented |
| `/career-guide` | `CareerGuidePage.tsx` (+ `CareerGuidanceWizard.tsx`, `CareerGuidanceResults.tsx`) | Implemented |
| `/methodology` | `MethodologyPage.tsx` | Implemented |
| `/privacy` | `PrivacyPage.tsx` | Implemented |
| `/contact` | `ContactPage.tsx` | Implemented |
| `*` | `NotFoundPage.tsx` | Implemented |
| `/admin/*` | **NONE** | **Not Implemented** (No Admin / Reviewer UI exists) |

### 2.2 API Scope Switching (`frontend/src/services/publicApi.ts` & `frontend/src/constants/env.ts`)
- `API_SCOPE_PREFIX = ENV.ENABLE_PREVIEW_MODE ? '/preview' : '/public'`.
- In production (`VITE_APP_ENV=production` or `PROD=true`), `resolveEnv()` explicitly blocks `VITE_ENABLE_PREVIEW_MODE=true`, `VITE_USE_SYNTHETIC_DEV_DATA=true`, and `localhost` API base URLs.

---

## 3. Summary Assessment
- **Implemented & Working:** Public discovery APIs, preview isolation, RBAC + two-person publication backend workflow, deterministic Career Guidance Engine, and all 14 public frontend routes.
- **Missing / Incomplete:**
  1. **No Admin / Reviewer Web UI** (`/admin` routes do not exist despite backend endpoints in `admin_publication.py`).
  2. **No deployment/infrastructure artifacts** (`Dockerfile`, `docker-compose.yml`, CI/CD workflows, or reverse-proxy/TLS config) in the repository.
