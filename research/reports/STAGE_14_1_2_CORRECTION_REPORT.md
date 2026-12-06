# Stage 14.1.2 — Frontend Contract Corrections and Security Hardening Report

**Project:** UniGuide Pakistan  
**Date:** 3 December 2026  
**Source Audit:** `research/reports/STAGE_14_1_1_INDEPENDENT_AUDIT.md`  
**Final Verdict:** **PASS WITH CONDITIONS**

---

## 1. Corrections Applied (Findings H-01 through M-04)

### 1. H-02 — Authentication Contract
- **Backend Evidence:** `backend/app/schemas/auth.py:13-17` (`TokenPairResponse`) returns `access_token`, `refresh_token`, `token_type`, and `role`. It does not return `expires_in`.
- **Correction:** Updated `TokenPairResponse` in `frontend/src/types/api.ts` to replace `expires_in: number` with `role: UserRole`. Checked all consumers (`frontend/src/api/client.ts`, `frontend/src/services/authApi.ts`); no consumer referenced `expires_in`.

### 2. H-03 — Publication Workflow Contract
- **Backend Evidence:** `backend/app/schemas/publication.py:9,17-24` (`WorkflowTransitionResponse`) returns `entity_type`, `entity_id`, `publication_state`, `submitted_by`, `approved_by`, `approved_at`, and `published_at`.
- **Correction:** Added `PublicationState` union type and updated `WorkflowTransitionResponse` in `frontend/src/types/api.ts` to match those exact fields (`submitted_by`, `approved_by`, `approved_at`, `published_at` typed as `string | null`), removing the fabricated `previous_state`, `current_state`, and `actor_user_id` fields. Checked `frontend/src/services/adminApi.ts`; no consumer referenced the removed fields.

### 3. M-01 — Logout and Refresh Sequencing
- **Backend Evidence:** `backend/app/api/v1/auth.py:20-28` (`POST /auth/refresh` rotates the refresh token; `POST /auth/logout` requires `get_current_user`).
- **Correction:**
  - Exported deduplicated `refreshAccessToken()` from `frontend/src/api/client.ts` and updated the `401` retry path so if a retried `/auth/logout` request had a rotated refresh token, `original.data` is updated to send `tokenStorage.getRefreshToken()`.
  - Updated `authApi.logout()` in `frontend/src/services/authApi.ts` to refresh first when `tokenStorage.getAccessToken()` is missing and a refresh token exists, read `tokenStorage.getRefreshToken()` *after* refresh, handle `401` on already-expired sessions without leaving stale tokens, and always call `tokenStorage.clear()` in `finally`.

### 4. M-02 — Login Refresh-Loop Prevention
- **Correction:** Added `isRefreshExcludedUrl()` in `frontend/src/api/client.ts` to exclude both `/auth/refresh` and `/auth/login` from automatic `401` refresh retries. `performRefresh()` uses bare `axios.post(...)` rather than `apiClient` to prevent recursive interceptor invocation, while eligible authenticated endpoints retain deduplicated `401` refresh-and-retry behavior.

### 5. M-03 — Production Environment Safeguards
- **Correction:** Added `resolveEnv(raw)` in `frontend/src/constants/env.ts` (and documented production constraints in `frontend/.env.example`):
  - In production (`VITE_APP_ENV === 'production'` or `PROD === true`), throws an explicit `Error` if `VITE_API_BASE_URL` is missing/empty, invalid, targets localhost (`localhost`, `127.0.0.1`, `::1`, `[::1]`, `0.0.0.0`), or if `VITE_USE_SYNTHETIC_DEV_DATA === 'true'`.
  - Retains the `http://127.0.0.1:8000/api/v1` fallback strictly for non-production development mode.

### 6. M-04 — Accessible Modal and Dropdown Behavior
- **Correction:**
  - Updated `frontend/src/components/ui/Modal.tsx`: added `aria-labelledby` via `useId()`, `Escape` key dismissal (honoring `event.defaultPrevented` so nested controls close first), backdrop-only click dismissal (`event.target === event.currentTarget`), `Tab`/`Shift+Tab` focus trapping, initial focus placement, and focus restoration on close.
  - Updated `frontend/src/components/ui/Dropdown.tsx`: added `aria-haspopup="menu"`, `aria-controls`, outside-click dismissal (`mousedown`), capture-phase `Escape` dismissal returning focus to the trigger (preventing nested `Modal` closure), and `ArrowDown`/`ArrowUp`/`Home`/`End`/`Tab` keyboard navigation.

### 7. H-01 — Authorized Build Verification
- **Check:** Ran `wsl.exe --status` (exited `1`: `The Windows Subsystem for Linux is not installed`). No WSL2 or Linux container environment is available on this host, and Windows Application Control policy was **not** bypassed.
- **Preserved Blocker:** `vite build` and `vite dev` remain blocked on this host by Windows Application Control denying `node_modules/@rollup/rollup-win32-x64-msvc/rollup.win32-x64-msvc.node` (`ERR_DLOPEN_FAILED`).
- **Exact Steps for Authorized Build Environment:**
  1. On a machine with WSL2 (`wsl --install`), Docker, or a Linux/authorized CI runner (or after an administrator adds a sanctioned Windows Application Control allowance for the workspace), change to `frontend/`.
  2. Run `npm ci` (or `npm install`) for the target platform.
  3. Run `npm run typecheck && npm run lint && npm run build`.
  4. Start `npm run preview` or `npm run dev` and verify the application shell in a browser.

---

## 2. Exact Files Modified / Added

- `frontend/src/types/api.ts` (H-02, H-03)
- `frontend/src/api/client.ts` (M-01, M-02)
- `frontend/src/services/authApi.ts` (M-01)
- `frontend/src/constants/env.ts` (M-03)
- `frontend/.env.example` (M-03)
- `frontend/src/components/ui/Modal.tsx` (M-04)
- `frontend/src/components/ui/Dropdown.tsx` (M-04)
- `frontend/tests/stage14_1_2.test.mjs` (added Stage 14.1.2 verification test suite using Node 24 built-in `node:test`)

No backend files, database records, or research CSVs were modified.

---

## 3. Verification Results & Exit Codes

| Check | Command | Exit Code | Result |
| :--- | :--- | :--- | :--- |
| TypeScript Check | `npm.cmd run typecheck` | `0` | Passed (0 errors) |
| ESLint | `npm.cmd run lint` | `0` | Passed (0 errors, 0 warnings) |
| Project Reference Build | `.\node_modules\.bin\tsc.cmd -b` | `0` | Passed (0 errors) |
| Stage 14.1.2 Unit Tests | `node --test tests/stage14_1_2.test.mjs` | `0` | 6/6 passed (contracts, env guards, login exclusion, logout/refresh rotation, expired logout, Modal/Dropdown ARIA & handlers) |
| Production Bundle | `npm.cmd run build` | `1` | `tsc -b` passed; `vite build` blocked by Windows Application Control on `rollup.win32-x64-msvc.node` (`ERR_DLOPEN_FAILED`) |
| WSL2 Check | `wsl.exe --status` | `1` | WSL2 not installed on host |

*Note: Browser runtime verification was not performed because `vite dev` / `vite build` cannot execute on this host under the current Application Control policy.*

---

## 4. Remaining Blockers & Verdict

- **Remaining Blocker:** Host Windows Application Control policy blocking `@rollup/rollup-win32-x64-msvc` (`H-01`), preventing local Vite bundling and browser shell verification on this workstation.
- **Final Verdict:** **PASS WITH CONDITIONS** — All 6 code-level findings (`H-02`, `H-03`, `M-01`, `M-02`, `M-03`, `M-04`) are resolved and verified via `tsc`, `eslint`, and 6/6 `node --test` checks; `H-01` requires running `npm run build` and browser verification in an authorized build environment before starting Stage 14.2.
