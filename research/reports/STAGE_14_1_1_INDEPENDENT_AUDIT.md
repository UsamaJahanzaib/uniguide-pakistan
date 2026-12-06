# Stage 14.1.1 — Independent Frontend Foundation Audit

**Project:** UniGuide Pakistan  
**Audit Date:** 3 December 2026  
**Scope:** `frontend/` and its integration with `backend/` (strict read-only audit)  
**Executive Verdict:** **PASS WITH CONDITIONS**

---

## 1. Executive Summary

The Stage 14.1 frontend foundation compiles cleanly under TypeScript (`tsc --noEmit` and `tsc -b`) and passes ESLint (`eslint .`) with zero errors and zero warnings. All 15 public and health/readiness endpoints in `frontend/src/services/publicApi.ts` match the FastAPI router paths, HTTP methods, query parameters, and Pydantic v2 response schemas in `backend/app/api/v1/public.py`, `backend/app/api/v1/health.py`, and `backend/app/schemas/public.py`.

However, **Stage 14.1 cannot be considered runtime-verified** on this Windows host, and two contract mismatches were found in the auth and admin TypeScript definitions:
1. Both `vite build` and `vite dev` fail immediately at startup (`ERR_DLOPEN_FAILED`) because Windows Application Control blocks the native addon `node_modules/@rollup/rollup-win32-x64-msvc/rollup.win32-x64-msvc.node`. **Browser verification of the application shell was not possible.**
2. `TokenPairResponse` and `WorkflowTransitionResponse` in `frontend/src/types/api.ts` do not match the actual backend schemas in `backend/app/schemas/auth.py` and `backend/app/schemas/publication.py`.
3. `Modal.tsx` does not implement Escape/backdrop dismissal despite `STAGE_14_1_DESIGN_SYSTEM.md` stating it does.

---

## 2. Verified Facts vs. Assumptions & Limitations

### Verified Facts (Directly Observed)
- `npm.cmd run typecheck` (`tsc --noEmit`) exited with code `0`.
- `npm.cmd run lint` (`eslint .`) exited with code `0` (0 errors, 0 warnings).
- `.\node_modules\.bin\tsc.cmd -b` exited with code `0`.
- `npm.cmd run build` (`tsc -b && vite build`) exited with code `1` at `vite build` due to Windows Application Control blocking `rollup.win32-x64-msvc.node`.
- `.\node_modules\.bin\vite.cmd --port 3000` exited with code `1` with the identical `ERR_DLOPEN_FAILED` error.
- `npm.cmd audit` exited with code `1` reporting 1 high-severity advisory (`zod <4.6.6`, GHSA-mrhx-c7xc-m3w5).
- No synthetic fixture files exist under `frontend/src/`.

### Unverified / Host-Limited Areas
- **Live Browser Rendering & Interactive UI:** Not verified because `vite dev` and `vite build` cannot load Rollup's native Windows binary under the host Application Control policy.
- **Runtime API Calls:** Not executed against a running FastAPI server in a browser.

---

## 3. Findings Classified by Severity

### High Severity

1. **[H-01] Vite Dev Server and Production Build Blocked by Windows Application Control (`ERR_DLOPEN_FAILED`)**
   - **Evidence:** `npm.cmd run build` and `.\node_modules\.bin\vite.cmd --port 3000` both fail at `node_modules/rollup/dist/native.js:102` (`requireWithFriendlyError`) when `process.dlopen` attempts to load `frontend/node_modules/@rollup/rollup-win32-x64-msvc/rollup.win32-x64-msvc.node`.
   - **Impact:** No production bundle (`dist/`) can be produced and no live browser verification of the shell can be performed on this host without an authorized policy or environment change.

2. **[H-02] `TokenPairResponse` TypeScript Contract Mismatch**
   - **Evidence:**
     - Backend (`backend/app/schemas/auth.py:13-17`): `TokenPairResponse` defines `access_token: str`, `refresh_token: str`, `token_type: str = "bearer"`, `role: str`. It does **not** return `expires_in`.
     - Frontend (`frontend/src/types/api.ts:232-237`): `TokenPairResponse` defines `expires_in: number` and omits `role: UserRole | string`.
   - **Impact:** Any consumer reading `expires_in` will receive `undefined` at runtime, and `role` from `/auth/login` or `/auth/refresh` is untyped.

3. **[H-03] `WorkflowTransitionResponse` TypeScript Contract Mismatch**
   - **Evidence:**
     - Backend (`backend/app/schemas/publication.py:17-24`): `WorkflowTransitionResponse` defines `entity_type`, `entity_id`, `publication_state`, `submitted_by`, `approved_by`, `approved_at`, `published_at`.
     - Frontend (`frontend/src/types/api.ts:246-252`): `WorkflowTransitionResponse` defines `entity_type`, `entity_id`, `previous_state`, `current_state`, `actor_user_id`.
   - **Impact:** Admin workflow transitions (`adminApi.transitionWorkflow`) would break at runtime if any UI component reads `current_state`, `previous_state`, or `actor_user_id`.

### Medium Severity

4. **[M-01] `authApi.logout()` Captures Refresh Token Before Potential `401` Token Rotation**
   - **Evidence:** `frontend/src/services/authApi.ts:16-25` reads `const refreshToken = tokenStorage.getRefreshToken()` *before* calling `apiClient.post('/auth/logout', { refresh_token: refreshToken })`. Backend `POST /auth/logout` (`backend/app/api/v1/auth.py:25-28`) requires `get_current_user` (a valid access token).
   - **Impact:** If the in-memory access token has expired (or was cleared by a page reload), the `401` interceptor in `frontend/src/api/client.ts:48-59` refreshes and rotates the refresh token, then retries `POST /auth/logout` with the already-captured old `refreshToken`.

5. **[M-02] `401` Refresh Interceptor Does Not Exclude `/auth/login`**
   - **Evidence:** `frontend/src/api/client.ts:47-48` excludes `/auth/refresh` (`isAuthRefresh`), but does not exclude `/auth/login`.
   - **Impact:** If a stale `refresh_token` exists in `sessionStorage` and a user submits wrong credentials to `/auth/login` (returning `401`), the interceptor will attempt a spurious `/auth/refresh` call.

6. **[M-03] Environment Config Silently Defaults to Localhost and Lacks Production Synthetic-Data Guard**
   - **Evidence:** `frontend/src/constants/env.ts:1-7` defaults `VITE_API_BASE_URL` to `'http://127.0.0.1:8000/api/v1'` without checking `VITE_APP_ENV === 'production'`, and allows `VITE_USE_SYNTHETIC_DEV_DATA === 'true'` even when `VITE_APP_ENV === 'production'`.
   - **Impact:** A misconfigured production build without `VITE_API_BASE_URL` would silently target `127.0.0.1:8000`. (Note: no synthetic data modules exist in `frontend/src/` today.)

7. **[M-04] `Modal.tsx` and `Dropdown.tsx` Lack Expected Keyboard / Outside-Click Dismissal**
   - **Evidence:**
     - `frontend/src/components/ui/Modal.tsx:16-38` renders `role="dialog"` and `aria-modal="true"`, but has no `Escape` key listener, no backdrop click handler, and no focus trap. (`research/reports/STAGE_14_1_DESIGN_SYSTEM.md` inaccurately describes it as having Escape/backdrop close.)
     - `frontend/src/components/ui/Dropdown.tsx:9-46` has no outside-click or `Escape` handler to close the menu, and lacks `aria-haspopup="menu"`.

### Low Severity

8. **[L-01] `adminApi` Partial Coverage & Missing Optional `source_url`**
   - **Evidence:** `backend/app/schemas/publication.py:12-14` (`WorkflowActionRequest`) accepts `{ reason, source_url? }`, and `backend/app/api/v1/admin_publication.py:93-140` also exposes `POST /admin/institutions` and `POST /admin/revisions/{entity_type}/{entity_id}`. `frontend/src/services/adminApi.ts:4-32` omits `source_url` and those two creation endpoints.

9. **[L-02] Hardcoded Hex Colors in Components vs. CSS Variables in `tokens.css`**
   - **Evidence:** `frontend/src/styles/tokens.css:1-43` defines `--color-*` custom properties, and `globals.css` uses them on `html`, but components such as `MainLayout.tsx`, `Modal.tsx`, `Dropdown.tsx`, `Tabs.tsx`, and `States.tsx` use hardcoded hex utilities (e.g., `bg-[#F4F6F5]`, `text-[#102C35]`) that match the token values rather than referencing `var(--color-*)`.

10. **[L-03] Missing "Skip to main content" Link in `MainLayout.tsx`**
    - **Evidence:** `frontend/src/layouts/MainLayout.tsx:12-85` uses proper landmarks (`header`, `nav`, `main`, `footer`) and `aria-expanded` on the mobile menu button, but lacks a keyboard skip link to `#main-content`.

11. **[L-04] `npm audit` High-Severity Advisory on `zod <4.6.6`**
    - **Evidence:** `npm.cmd audit` reports `GHSA-mrhx-c7xc-m3w5` (`zod <4.6.6`, memory exhaustion on oversized constrained collections). Upgrading to `zod@4.6.7` is a breaking major upgrade and `@hookform/resolvers` (`^3.9.1`) targets Zod v3.

---

## 4. Detailed Verification Matrix

### API Contract Comparison
- **Public & Health Endpoints (`publicApi.ts` vs `backend/app/api/v1/public.py` & `health.py`):**
  - `GET /health`, `GET /ready` — **Match**
  - `GET /public/universities`, `GET /public/universities/{slug}`, `GET /public/universities/{slug}/campuses`, `GET /public/campuses/{campus_id}` — **Match**
  - `GET /public/programs`, `GET /public/programs/{program_id}`, `GET /public/programs/{program_id}/eligibility` — **Match**
  - `GET /public/offerings`, `GET /public/admissions`, `GET /public/fees`, `GET /public/scholarships`, `GET /public/accreditations`, `POST /public/compare` — **Match**
  - `PublicUniversitySummary`, `PublicUniversityDetail`, `PublicCampusOut`, `PublicProgramSummary`, `PublicProgramDetail`, `PublicOfferingOut`, `PublicAccreditationOut`, `PublicEligibilityResponse`, `PublicAdmissionOut`, `PublicFeeScheduleOut`, `PublicFeeComponentOut`, `PublicScholarshipOut`, `CompareRequest`, `CompareResponse`, `PaginatedResponse` — **Match**
- **Error Envelope (`errors.ts` vs `backend/app/core/exceptions.py`):**
  - `NormalizedApiError` parses `{ error: { code, message, request_id, details } }` and `retry-after` header — **Match**
- **Auth & Admin Schemas:**
  - `TokenPairResponse` — **Mismatch** (`H-02`)
  - `WorkflowTransitionResponse` — **Mismatch** (`H-03`)
  - `UserSummary`, `RevisionResponse`, `LoginFormValues` — **Match**

### Build & Runtime Checks (Re-run 3 December 2026)
| Check | Command | Exit Code | Outcome |
| :--- | :--- | :--- | :--- |
| TypeScript Check | `npm.cmd run typecheck` | `0` | Passed (0 errors) |
| ESLint | `npm.cmd run lint` | `0` | Passed (0 errors, 0 warnings) |
| Type-Project Build | `.\node_modules\.bin\tsc.cmd -b` | `0` | Passed (0 errors) |
| Full Vite Build | `npm.cmd run build` | `1` | Blocked at `vite build` by Windows Application Control on `rollup.win32-x64-msvc.node` |
| Vite Dev Server | `.\node_modules\.bin\vite.cmd --port 3000` | `1` | Blocked at startup by Windows Application Control on `rollup.win32-x64-msvc.node` |
| Security Audit | `npm.cmd audit` | `1` | 1 high advisory (`zod <4.6.6`, breaking v4 fix) |

---

## 5. Rollup `ERR_DLOPEN_FAILED` Investigation & Authorized Alternatives

- **Root Cause:** Windows Application Control (WDAC / Smart App Control) enforces signature/trust policy on native `.node` DLLs loaded via `process.dlopen`. `@rollup/rollup-win32-x64-msvc` ships an unsigned native binary (`rollup.win32-x64-msvc.node`), so Node.js (`v24.20.0`) is denied permission by the OS before Vite can bundle or serve files.
- **Authorized Alternatives (No Policy Bypass):**
  1. **Host Policy Exception (Admin-Authorized):** Have the workstation administrator/owner add a sanctioned WDAC/Smart App Control rule or exclusion for the project workspace / authorized build toolchain.
  2. **Authorized Build Environment:** Run `npm run dev` and `npm run build` inside an authorized WSL2 Linux distribution, Docker container, or CI runner where Linux/authorized binaries execute cleanly.

---

## 6. Prioritized Corrective Actions (For Next Stage Before 14.2)

1. **[P0 — Environment]** Resolve the host Rollup `ERR_DLOPEN_FAILED` block via an authorized WSL2/container/CI environment or host Application Control allowance, then run `npm run build` and verify the rendered shell in a browser.
2. **[P1 — Contracts]** Fix `TokenPairResponse` (`frontend/src/types/api.ts:232-237`) to use `role` instead of `expires_in`, and fix `WorkflowTransitionResponse` (`frontend/src/types/api.ts:246-252`) to match `backend/app/schemas/publication.py:17-24`.
3. **[P2 — Auth & Env]** Fix `authApi.logout()` (`frontend/src/services/authApi.ts:16-25`) so it reads `tokenStorage.getRefreshToken()` after any token refresh (or before clearing), exclude `/auth/login` from the `401` refresh interceptor in `client.ts:47`, and add production guards in `env.ts` so `VITE_APP_ENV === 'production'` requires an explicit `VITE_API_BASE_URL` and rejects `VITE_USE_SYNTHETIC_DEV_DATA=true`.
4. **[P3 — UI & A11y]** Add `Escape` and backdrop/outside-click handlers to `Modal.tsx` and `Dropdown.tsx`, update `STAGE_14_1_DESIGN_SYSTEM.md` only after implementation, and add a skip-to-content link in `MainLayout.tsx`.
5. **[P4 — Dependencies]** Track `zod` v4 compatibility with `@hookform/resolvers` and upgrade when a compatible resolver release is adopted.
