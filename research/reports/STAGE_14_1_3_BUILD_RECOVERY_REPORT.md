# Stage 14.1.3 — Build Recovery Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Scope:** `frontend/` build reproducibility & Rollup `ERR_DLOPEN_FAILED` investigation  
**Status:** **PASS (Production Build Reproducible on Host)**

---

## 1. Root-Cause Investigation of Previous Build Blocker

- **Environment Inspected:**
  - Node.js: `v24.20.0` (`win32-x64`)
  - npm: `11.19.0`
  - Rollup: `4.69.3` (`node_modules/@rollup/rollup-win32-x64-msvc/rollup.win32-x64-msvc.node`, `2,825,728` bytes, Authenticode status `NotSigned`)
  - Vite: `6.4.6`
  - `npm.cmd ls --depth=0`: exited `0` with all 23 top-level packages intact.
- **Root Cause Confirmed:** The Stage 14.1–14.1.2 `ERR_DLOPEN_FAILED` error was **not** a missing optional dependency, corrupt `node_modules`, or incompatible Node.js version. It was caused solely by the Windows host's Application Control policy blocking the unsigned native addon `rollup.win32-x64-msvc.node`.
- **Recovery:** Following the system restart between 3 December and 4 December 2026, the host permitted loading `@rollup/rollup-win32-x64-msvc` without any dependency modifications, `package-lock.json` edits, or security-control bypasses.

---

## 2. Reproducible Production Build Verification

| Check | Command | Exit Code | Output Summary |
| :--- | :--- | :--- | :--- |
| TypeScript Check | `npm.cmd run typecheck` (`tsc --noEmit`) | `0` | 0 errors |
| ESLint Check | `npm.cmd run lint` (`eslint .`) | `0` | 0 errors, 0 warnings |
| Project Type Build | `.\node_modules\.bin\tsc.cmd -b` | `0` | 0 errors |
| Production Bundle | `VITE_APP_ENV=production VITE_API_BASE_URL=https://api.uniguide.edu.pk/api/v1 VITE_USE_SYNTHETIC_DEV_DATA=false npm.cmd run build` | `0` | Built in `2.81s`; `1714` modules transformed |

### Generated Production Assets (`frontend/dist/`)
- `dist/index.html` (`0.80 kB`, gzip `0.47 kB`) — references hashed module JS and CSS assets cleanly.
- `dist/assets/index-Bi-I967i.css` (`20.03 kB`, gzip `4.93 kB`)
- `dist/assets/index-BmzTLXM_.js` (`426.52 kB`, gzip `138.07 kB`)

### Production Configuration Leakage Check
- `env.ts` (`resolveEnv()`) enforces that production builds reject unset `VITE_API_BASE_URL`, `localhost`/`127.0.0.1` URLs, and `VITE_USE_SYNTHETIC_DEV_DATA=true`.
- **Observation:** `Select-String` against the compiled JS bundle detected 1 occurrence of `127.0.0.1:8000` (from the `DEFAULT_DEV_API_BASE_URL` constant in `src/constants/env.ts`, which is only used in non-production mode). Production builds must still supply `VITE_API_BASE_URL` at build time, as tested above.
