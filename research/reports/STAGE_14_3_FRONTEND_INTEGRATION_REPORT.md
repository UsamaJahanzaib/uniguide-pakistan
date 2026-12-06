# Stage 14.3 — Frontend Integration Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Frontend:** `http://localhost:3000/` | **Backend:** Real FastAPI + `uniguide_test_6b` (`http://127.0.0.1:8000`)

---

## 1. Real Browser Integration Flows Verified (`062cc07b-539c-4a45-bc90-de59100779eb`)

1. **Homepage (`/`):** Rendered cleanly with `0` console errors and `0` failed requests; submitting `"NUST"` in hero search navigated to `/universities?q=NUST`.
2. **University Discovery (`/universities?q=NUST`):**
   - Frontend sent `GET http://127.0.0.1:8000/api/v1/public/universities?q=NUST&sort=canonical_name&page=1&page_size=12` -> **HTTP `200`** (`items: []`, `total: 0`).
   - Zero draft institutions exposed; UI rendered honest `EmptyState` (`"No published universities match your filters"` + `"Reset all filters"`).
   - Clicking `"Reset all filters"` navigated to `/universities`, queried real FastAPI (`200`, `total: 0`), and persisted `EmptyState`.
3. **Invalid URL Parameter (`/universities?sector=invalid_sector`):**
   - Frontend Zod validation caught invalid `sector`, displayed warning banner, reset Sector dropdown to `"All sectors"`, and sent a clean request (`200`, `total: 0`).
4. **Unknown / Draft Slug (`/universities/nust`):**
   - Frontend sent `GET http://127.0.0.1:8000/api/v1/public/universities/nust` -> **HTTP `404`** (`Published university 'nust' not found`).
   - UI rendered `ErrorState` (`"University not found"`, `"Published university 'nust' not found"`, `"Try again"`, `"Return to Universities Directory"`).

## 2. Synthetic vs. Real Backend Scope Distinction

- **Verified against Real FastAPI + PostgreSQL (`uniguide_test_6b`):** Readiness, OpenAPI, empty published dataset behavior, filter reset, invalid URL param recovery, draft non-exposure, and real 404 error-envelope parsing.
- **Verified against Synthetic Fixture Server only (Stage 14.2):** Populated-row pagination (`Page 2 of 2`) and populated 6-tab profile rendering, because `uniguide_test_6b` has `0` published rows.
