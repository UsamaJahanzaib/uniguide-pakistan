# Stage 14.8 — Test Coverage Audit

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## 1. Existing Test Inventory (21 Frontend Tests + 6 Backend Tests)

*(No code-coverage percentage tool is configured; exact test counts are reported.)*

| Suite File | Tests | Feature Coverage |
| :--- | :--- | :--- |
| `frontend/tests/stage14_1_2.test.mjs` | `7` | `H-02`/`H-03` contracts, `M-03` env guards, `M-01`/`M-02` auth refresh/logout, `M-04` Modal/Dropdown ARIA, `NotFoundPage` a11y |
| `frontend/tests/stage14_4.test.mjs` | `3` | `programSearchSchema`, `ProgramsPage` backend-only filters, `ProgramDetailPage` separation notices |
| `frontend/tests/stage14_5.test.mjs` | `3` | `admissionSearchSchema`, `AdmissionsPage` 6 states, `ProgramDetailPage` `structured_criteria` |
| `frontend/tests/stage14_6.test.mjs` | `4` | `feeSearchSchema`, `scholarshipSearchSchema`, no fee totals, scholarship unknown availability |
| `frontend/tests/stage14_7.test.mjs` | `4` | `compareSearchSchema`, `CompareContext` max-4/dup guards, `publicApi.compare` 200/404, `ComparePage` rules |
| `backend/tests/test_stage10_11_unit.py` | `6` | Backend unit & publication workflow tests |

## 2. Untested / Deferred Areas & Final E2E Plan

- **Untested in Live Browser:**
  - Real populated university data (`uniguide_test_6b` has `0` published rows).
  - `Dropdown.tsx` (orphaned) and `authApi`/`adminApi` UI flows (no admin/auth UI in public Stage 14 scope).
  - Content pages (`/methodology`, `/privacy`, `/contact`, `/career-guide`).
- **Recommended Final E2E Plan (Stage 14.8 Phase 2+):**
  1. Verify newly implemented Methodology/Privacy/Contact pages and HomePage `/fees` card in browser.
  2. Verify `React.lazy()` route chunk splitting reduces initial bundle size below `500 kB`.
  3. Verify `popstate` filter-input sync and skip-to-content link in browser.
  4. Run full `typecheck`, `lint`, `tsc -b`, `21+` unit tests, `vite build`, and `pytest`.
