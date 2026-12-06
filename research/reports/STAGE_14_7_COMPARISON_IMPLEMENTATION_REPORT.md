# Stage 14.7 — Comparison Implementation Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Implemented Modules:**
- `frontend/src/features/compare/compareContextDef.ts`
- `frontend/src/features/compare/CompareContext.tsx`
- `frontend/src/hooks/useCompareSelection.ts`
- `frontend/src/components/compare/CompareTray.tsx`
- `frontend/src/pages/ComparePage.tsx`
- `frontend/src/schemas/search.ts` (`compareSearchSchema`, `compareUuidSchema`)
- `frontend/src/hooks/usePublicQueries.ts` (`useCompareQuery`)
- `frontend/src/pages/UniversitiesPage.tsx` (`Add to Compare` / `In Compare`)
- `frontend/src/pages/UniversityProfilePage.tsx` (`Add to Compare` / `In Compare`)
- `frontend/src/layouts/MainLayout.tsx`, `frontend/src/app/App.tsx`, `frontend/src/routes/router.tsx`

---

## 1. Selection & URL Synchronization

- Supports **2 to 4** universities (`MAX_COMPARE_INSTITUTIONS = 4`), preventing duplicate selections and >4 selections.
- Users can add/remove universities from `/universities`, `/universities/:slug`, the persistent `CompareTray`, or directly on `/compare`.
- Selections synchronize with `/compare?institutions=uuid1,uuid2` across page refresh and browser back/forward navigation.
- Displays a clear prompt when `<2` universities are selected and handles invalid UUIDs or extra IDs cleanly.

## 2. Comparison Dimensions & Governance

- Backed by `POST /api/v1/public/compare` (`institution_ids` only; first-release institution comparison).
- Displays **Institution Overview**, **Published Campuses** (with `hec_recognition_status`), **Programs by Level**, **Current Admissions** (count + `NO_CURRENT_OPEN_ADMISSIONS` caveats), **Current Fee Schedules** (count + links to `/fees`), and **Provenance & Caveats**.
- Zero rankings, zero scores, zero automatic winners, and zero total-fee calculations.
- **All-or-Nothing `404` Recovery:** Explains unavailability when any selected ID is missing/unpublished and lets users remove individual IDs, clear all, or return to `/universities`.
- **Responsive Design:** Sticky left-column side-by-side table (`hidden md:block`) on Desktop/Tablet and stacked cards (`md:hidden`) on Mobile.
