# Stage 14.2 — Architecture Review

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Scope:** Pre-implementation inspection of `frontend/` and `backend/` public API contracts

---

## 1. Existing Frontend Foundation (`frontend/src/`)

- **Layout & Navigation (`src/layouts/MainLayout.tsx`, `src/constants/navigation.ts`):**
  - Sticky header with brand logo, 8 desktop nav links (`Home`, `Universities`, `Degrees`, `Compare`, `Admissions`, `Scholarships`, `Career Guide`, `About / Methodology`), responsive mobile drawer, `<main>` (`max-w-[1280px]`), and footer.
- **Design System (`src/styles/tokens.css`, `src/components/ui/`):**
  - Brand palette: Deep Teal (`#102C35`), Action Teal (`#367E75`), Gold (`#D9B45B`), Off-white background (`#F4F6F5`), Surface (`#FFFFFF`), Primary text (`#172A30`), Secondary text (`#64747A`), Border (`#E2E8E7`).
  - Reusable UI primitives ready for immediate use: `Button`, `Input`, `SearchField`, `Select`, `Card`, `Badge` (semantic variants `hec_recognized`, `program_accredited`, `conditional`, `historical`, `unverified`, `restricted`, `neutral`), `Tabs`, `Table`, `Pagination`, `Breadcrumbs`, `Modal`, `Dropdown`, `Skeleton`, `LoadingState`, `EmptyState`, `ErrorState`.
- **API & Query Layer (`src/api/client.ts`, `src/services/publicApi.ts`, `src/hooks/usePublicQueries.ts`, `src/types/api.ts`):**
  - `publicApi` covers all 13 `/api/v1/public/*` endpoints plus `/health` and `/ready`.
  - `usePublicQueries.ts` currently exports hooks for `universities`, `universityDetail`, `programs`, and `compare`. Additional query hooks are needed for `admissions`, `fees`, `scholarships`, `accreditations`, and `offerings` to populate the University Profile page tabs.
- **Routing (`src/routes/router.tsx`):**
  - Currently maps `/`, `/universities`, `/programs`, `/compare`, `/admissions`, `/scholarships`, `/career-guide`, `/methodology`, `/privacy`, `/contact` to `PlaceholderSectionPage`, plus `*` to `NotFoundPage`.
  - Needs `/universities/:slug` route added for University Profile pages.

---

## 2. Backend Public API Contract (`backend/app/api/v1/public.py`, `backend/app/repositories/public.py`)

- **Strict Publication Boundary:** All `/api/v1/public/*` endpoints query `published_*` PostgreSQL views via `get_public_db` (`uniguide_public_ro`). Draft records are never exposed.
- **`GET /api/v1/public/universities`:**
  - Supported query params: `q` (name/short-name `ILIKE`), `sector` (`public` | `private`), `province` (exact `province_territory`), `city` (`ILIKE`), `institution_type` (exact match), `sort` (`canonical_name` | `city`), `page` (`>= 1`), `page_size` (`1..100`).
  - Returns `PaginatedResponse<PublicUniversitySummary>` (`items`, `total`, `page`, `page_size`, `total_pages`).
- **`GET /api/v1/public/universities/{slug}`:**
  - Returns `PublicUniversityDetail`: institution metadata (`canonical_name`, `official_name_as_published`, `short_name`, `slug`, `sector`, `institution_type`, `has_classification_caveat`, `province_territory`, `city`, `official_website_url`, `chartered_by`, `operational_status`, `verification_status`, `campuses`, `program_counts_by_level`, `provenance`, `caveats`).
  - **Contract Note:** `PublicUniversityDetail` does **not** include a free-text `description` field. The UI must not fabricate one; it should display verified institutional facts (`official_name_as_published`, `chartered_by`, `operational_status`, `verification_status`, `provenance`, `caveats`).
- **Profile Sub-Resources (by `institution_id`):**
  - `GET /api/v1/public/programs?institution_id=...`
  - `GET /api/v1/public/offerings?institution_id=...`
  - `GET /api/v1/public/accreditations?institution_id=...`
  - `GET /api/v1/public/admissions?scope=all|current|historical&institution_id=...`
  - `GET /api/v1/public/fees?scope=all|current|historical&institution_id=...`
  - `GET /api/v1/public/scholarships?institution_id=...`

---

## 3. Local Environment Observation

- Local PostgreSQL (`127.0.0.1:55432`) is currently not listening (`TCP connect failed`), and system Python 3.12 does not have `pytest`/`uvicorn` on PATH.
- We will verify whether a local PostgreSQL service or Python virtual environment can be used cleanly in Step 5, and also implement thorough frontend unit/integration tests and live browser verification.
