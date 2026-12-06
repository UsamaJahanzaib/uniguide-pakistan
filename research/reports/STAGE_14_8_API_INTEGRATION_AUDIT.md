# Stage 14.8 — API & Integration Audit

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## 1. Verification Matrix by Page (Strict Separation)

| Page / Route | Real Backend + Real Data | Real Backend + 0 Published Data (`uniguide_test_6b`) | Isolated Synthetic Fixture API | Automated Tests Only |
| :--- | :--- | :--- | :--- | :--- |
| `/` (`HomePage`) | Not tested (0 published) | **Browser-Verified** (Stage 14.3) | **Browser-Verified** (Stage 14.2) | Yes |
| `/universities` | Not tested (0 published) | **Browser-Verified** (Stage 14.3) | **Browser-Verified** (Stage 14.2, 14.7) | Yes |
| `/universities/:slug` | Not tested (0 published) | **Browser-Verified** 404 (Stage 14.3) | **Browser-Verified** (Stage 14.2, 14.6, 14.7) | Yes |
| `/programs`, `/programs/:id` | Not tested (0 published) | API `200`/`404` verified (Stage 14.3) | **Browser-Verified** (Stage 14.4, 14.5) | Yes |
| `/admissions` | Not tested (0 published) | API `200` verified (Stage 14.3) | **Browser-Verified** (Stage 14.5) | Yes |
| `/fees`, `/scholarships` | Not tested (0 published) | API `200` verified (Stage 14.3) | **Browser-Verified** (Stage 14.6) | Yes |
| `/compare` | Not tested (0 published) | Not tested in browser | **Browser-Verified** (Stage 14.7) | Yes |
| Auth / Admin (`authApi`, `adminApi`) | Not tested | Not tested | Not tested in browser | **Automated Tests Only** |

---

## 2. Integration, Caching & Performance Findings

- **Bundle Size & Code Splitting (`P2`):** `vite build` produces a single `597.57 kB` JS chunk (`> 500 kB` Vite warning) because `router.tsx` eagerly imports all pages without `React.lazy()`.
- **100-University Dropdown Cap (`P2`):** `UniversitiesPage` (via `ComparePage`), `ProgramsPage`, `AdmissionsPage`, `FeesPage`, and `ScholarshipsPage` call `useUniversitiesQuery({ page: 1, page_size: 100 })` to populate university selectors and resolve `institution_id` -> `canonical_name`. Once >100 of the 285 universities are published, institutions beyond the first 100 will be missing from dropdowns and name lookups.
- **Query Caching (`QueryProvider.tsx`):** `staleTime: 60_000`, `retry: 1`, `refetchOnWindowFocus: false`; `useCompareQuery` sets `retry: false` so `404` recovery renders immediately.
- **Production Config (`env.ts`):** `resolveEnv` rejects unset/localhost `VITE_API_BASE_URL` and `VITE_USE_SYNTHETIC_DEV_DATA=true` in production.
