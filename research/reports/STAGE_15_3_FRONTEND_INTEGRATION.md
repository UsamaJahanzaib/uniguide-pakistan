# Stage 15.3 — Frontend Preview Integration (`STAGE_15_3_FRONTEND_INTEGRATION.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.3 Phase 3 — Frontend Preview Integration  
**Date:** 2026-12-05  

---

## 1. Files Modified / Created

| File | Change |
| :--- | :--- |
| [env.ts](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/constants/env.ts#L1-L49) | Added `VITE_ENABLE_PREVIEW_MODE` -> `ENV.ENABLE_PREVIEW_MODE` (`false` by default; throws configuration error if enabled in `production`). |
| [publicApi.ts](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/services/publicApi.ts#L22-L103) | Added `API_SCOPE_PREFIX = ENV.ENABLE_PREVIEW_MODE ? '/preview' : '/public'` across all student-facing API calls; `/public/*` behavior is unchanged when preview mode is disabled. |
| [MainLayout.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/layouts/MainLayout.tsx#L90-L97) | Added persistent, accessible banner on every route when `ENV.ENABLE_PREVIEW_MODE` is `true`: `"DEVELOPMENT PREVIEW — Data includes draft, unverified, historical and incomplete records. This is not official published university information."` |
| [stage15_3_preview.test.mjs](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/tests/stage15_3_preview.test.mjs) | Added automated tests for `resolveEnv`, `publicApi` routing, and `MainLayout` preview banner. |

---

## 2. Frontend Regression Results

- `npm.cmd run typecheck`: **PASS** (exit 0)
- `npm.cmd run lint`: **PASS** (exit 0)
- `npm.cmd run build`: **PASS** (`1755` modules, `5.58s`)
- `node --test` (all 8 test suites): **32/32 passed** (`0` failed, `0` skipped)
