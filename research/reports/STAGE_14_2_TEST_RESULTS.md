# Stage 14.2 — Test Results

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## 1. Automated Static & Unit Checks

| Check | Command | Exit Code | Result |
| :--- | :--- | :--- | :--- |
| TypeScript Check | `npm.cmd run typecheck` | `0` | Passed (0 errors) |
| ESLint Check | `npm.cmd run lint` | `0` | Passed (0 errors, 0 warnings) |
| Project Type Build | `.\node_modules\.bin\tsc.cmd -b` | `0` | Passed (0 errors) |
| Frontend Regression Suite | `node --test tests/stage14_1_2.test.mjs` | `0` | **7/7 passed** |
| Production Vite Build | `VITE_APP_ENV=production VITE_API_BASE_URL=https://api.uniguide.edu.pk/api/v1 VITE_USE_SYNTHETIC_DEV_DATA=false npm.cmd run build` | `0` | Built in `7.80s` (`dist/index.html`, `25.28 kB` CSS, `532.75 kB` JS) |

---

## 2. Browser Verification Results (`http://localhost:3000/`, Subagent `35c328c8-7e37-45bb-93c0-754b0ce8b368`)

| Test Case | Result | Key Observations |
| :--- | :--- | :--- |
| Homepage render & hero search (`SNUT`) | **PASS** | Navigated to `/universities?q=SNUT`, rendered `Synthetic National University of Technology`, 0 console errors |
| Pagination (`Page 1 of 2` -> `Next` -> `Page 2 of 2`) | **PASS** | 12 items on page 1, 2 items on page 2 (14 total) |
| Sector filter (`private`) | **PASS** | Filtered to 7 private synthetic institutions |
| Empty state (`?q=nonexistent-xyz`) & reset | **PASS** | Rendered `EmptyState` and `Reset all filters` restored directory |
| API 500 Error state (`?q=trigger-error`) | **PASS** | Rendered `ErrorState` (`Simulated API error for Stage 14.2 testing.`) + `Try again` |
| Invalid URL param (`?sector=invalid_sector`) | **PASS** | Showed warning banner and reset filters cleanly |
| University Profile (`/universities/synth-tech-uni`) | **PASS** | Verified header, provenance, governance notice, and all 6 tabs (`Campuses`, `Programs`, `Accreditations`, `Admissions`, `Fees`, `Scholarships`) |
| Profile 404 (`/universities/unknown-uni`) | **PASS** | Rendered `University not found` ErrorState + back link |
| Responsive Desktop (`1280x800`), Tablet (`768x1024`), Mobile (`390x844`) | **PASS** | 0 horizontal overflow, 0 unexpected console errors |
