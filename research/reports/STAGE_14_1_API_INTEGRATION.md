# Stage 14.1 — API Integration Architecture

**Project:** UniGuide Pakistan  
**Backend Contract:** FastAPI `/api/v1` (30-operation contract)  
**Frontend Modules:** `src/types/api.ts`, `src/api/*`, `src/services/*`, `src/hooks/usePublicQueries.ts`, `src/schemas/*`

---

## 1. HTTP Client & Error Normalization

- **`src/api/client.ts`:**
  - Configures `apiClient` (`axios.create`) with `baseURL: ENV.API_BASE_URL`, `15000ms` timeout, and JSON headers.
  - Request interceptor injects `Authorization: Bearer <accessToken>` when present in `tokenStorage`.
  - Response interceptor handles `401` responses by performing a single deduplicated `POST /auth/refresh` call (if a refresh token exists) and retrying the original request; on refresh failure it clears tokens via `tokenStorage.clear()`.
- **`src/api/errors.ts`:**
  - Normalizes Axios/network/validation responses into a typed `ApiError` (`status`, `code`, `message`, `details`) via `normalizeApiError()`.

---

## 2. Typed Service Layer

### Public API (`src/services/publicApi.ts`)
Aligned to `backend/app/schemas/public.py` and `backend/app/schemas/common.py`:
- `getHealth()` -> `GET /health`
- `getReady()` -> `GET /ready`
- `listUniversities(params)` -> `GET /public/universities`
- `getUniversityBySlug(slug)` -> `GET /public/universities/{slug}`
- `listUniversityCampuses(slug, recognizedOnly)` -> `GET /public/universities/{slug}/campuses`
- `getCampus(campusId)` -> `GET /public/campuses/{campusId}`
- `listPrograms(params)` -> `GET /public/programs`
- `getProgramDetail(programId)` -> `GET /public/programs/{programId}`
- `getProgramEligibility(programId)` -> `GET /public/programs/{programId}/eligibility`
- `listOfferings(params)` -> `GET /public/offerings`
- `listAdmissions(params)` -> `GET /public/admissions`
- `listFees(params)` -> `GET /public/fees`
- `listScholarships(params)` -> `GET /public/scholarships`
- `listAccreditations(params)` -> `GET /public/accreditations`
- `compare(payload)` -> `POST /public/compare`

### Auth & Admin API (`src/services/authApi.ts`, `src/services/adminApi.ts`)
- `authApi`: `login` (`POST /auth/login`), `me` (`GET /auth/me`), `logout` (`POST /auth/logout`).
- `adminApi`: `transitionWorkflow` (`POST /admin/workflow/{entityType}/{entityId}/{action}`), `transitionRevision` (`POST /admin/revisions/{revisionId}/{action}`), `listJobs` (`GET /admin/jobs`).

---

## 3. React Query & Validation Foundation

- **`src/app/QueryProvider.tsx`:** Configures `QueryClient` with `staleTime: 60_000`, `retry: 1`, and `refetchOnWindowFocus: false`.
- **`src/hooks/usePublicQueries.ts`:** Exports structured query keys (`publicQueryKeys`) and typed hooks (`useUniversitiesQuery`, `useUniversityDetailQuery`, `useProgramsQuery`, `useAdmissionsQuery`, `useScholarshipsQuery`, `useCompareMutation`).
- **`src/schemas/auth.ts` & `src/schemas/search.ts`:** Zod schemas (`loginSchema`, `universitySearchSchema`, `programSearchSchema`) ready for React Hook Form integration.
- **Provenance & Caveats:** `src/types/api.ts` preserves `ProvenanceRef` and `CaveatItem` fields on public responses so UI components in Stage 14.2+ render official source citations and data caveats without stripping governance metadata.
