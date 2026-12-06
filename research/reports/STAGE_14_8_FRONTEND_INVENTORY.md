# Stage 14.8 — Frontend Inventory

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Scope:** Complete read-only inventory of `frontend/src/` (`56` files) and `frontend/tests/` (`5` files)

---

## 1. Routes & Pages (`frontend/src/routes/router.tsx`)

| Route | Page Component | Status | Navigation Entry |
| :--- | :--- | :--- | :--- |
| `/` | `HomePage` (`src/pages/HomePage.tsx`) | Implemented & Browser-Verified (Stage 14.2/14.3) | `MAIN_NAV_ITEMS` ("Home") |
| `/universities` | `UniversitiesPage` (`src/pages/UniversitiesPage.tsx`) | Implemented & Browser-Verified (Stage 14.2/14.3/14.7) | `MAIN_NAV_ITEMS` ("Universities") |
| `/universities/:slug` | `UniversityProfilePage` (`src/pages/UniversityProfilePage.tsx`) | Implemented & Browser-Verified (Stage 14.2/14.3/14.6/14.7) | Linked from `/universities` & `/compare` |
| `/programs` | `ProgramsPage` (`src/pages/ProgramsPage.tsx`) | Implemented & Browser-Verified (Stage 14.4) | `MAIN_NAV_ITEMS` ("Degrees") |
| `/programs/:programId` | `ProgramDetailPage` (`src/pages/ProgramDetailPage.tsx`) | Implemented & Browser-Verified (Stage 14.4/14.5) | Linked from `/programs` |
| `/compare` | `ComparePage` (`src/pages/ComparePage.tsx`) | Implemented & Browser-Verified (Stage 14.7) | `MAIN_NAV_ITEMS` ("Compare") + `CompareTray` |
| `/admissions` | `AdmissionsPage` (`src/pages/AdmissionsPage.tsx`) | Implemented & Browser-Verified (Stage 14.5) | `MAIN_NAV_ITEMS` ("Admissions") |
| `/fees` | `FeesPage` (`src/pages/FeesPage.tsx`) | Implemented & Browser-Verified (Stage 14.6) | `MAIN_NAV_ITEMS` ("Fees") |
| `/scholarships` | `ScholarshipsPage` (`src/pages/ScholarshipsPage.tsx`) | Implemented & Browser-Verified (Stage 14.6) | `MAIN_NAV_ITEMS` ("Scholarships") |
| `/career-guide` | `PlaceholderSectionPage` | **Placeholder ("Stage 14.1 Foundation Route")** | `MAIN_NAV_ITEMS` ("Career Guide") |
| `/methodology` | `PlaceholderSectionPage` | **Placeholder ("Stage 14.1 Foundation Route")** | `MAIN_NAV_ITEMS` ("About / Methodology") & `FOOTER_LINKS` |
| `/privacy` | `PlaceholderSectionPage` | **Placeholder ("Stage 14.1 Foundation Route")** | `FOOTER_LINKS` ("Privacy Policy") |
| `/contact` | `PlaceholderSectionPage` | **Placeholder ("Stage 14.1 Foundation Route")** | `FOOTER_LINKS` ("Contact") |
| `*` | `NotFoundPage` (`src/pages/NotFoundPage.tsx`) | Implemented & Browser-Verified (Stage 14.1.3) | Fallback |

**Broken / Missing Anchor:** `FOOTER_LINKS` (`src/constants/navigation.ts:20`) links to `/methodology#corrections`, which targets a non-existent placeholder page without a `#corrections` section.

---

## 2. Shared Components, Contexts, Services & Hooks

- **Layout & Feedback:** `MainLayout.tsx`, `CompareTray.tsx`, `ErrorBoundary.tsx`.
- **Governance:** `ProvenanceNote.tsx`, `CaveatList.tsx`.
- **UI Primitives (`src/components/ui/`):** `Badge.tsx`, `Breadcrumbs.tsx`, `Button.tsx`, `Card.tsx`, `Dropdown.tsx` *(orphaned — unused in any page)*, `Input.tsx`, `Modal.tsx` *(used in `AdmissionsPage`, `FeesPage`)*, `Pagination.tsx`, `SearchField.tsx`, `Select.tsx`, `States.tsx` (`Skeleton`, `LoadingState`, `EmptyState`, `ErrorState`), `Table.tsx` *(orphaned — `ComparePage` uses a custom sticky-column `<table>`)*, `Tabs.tsx` *(used in `UniversityProfilePage`)*.
- **API & Query Layer:** `api/client.ts`, `api/errors.ts`, `api/tokenStorage.ts`, `services/publicApi.ts`, `services/authApi.ts` *(foundation-only)*, `services/adminApi.ts` *(foundation-only)*, `hooks/usePublicQueries.ts`, `features/auth/AuthContext.tsx`, `features/compare/CompareContext.tsx`, `hooks/useCompareSelection.ts`.
