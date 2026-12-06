# Stage 14.6 — Frontend Feasibility Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Final Verdict:** **READY WITH CONDITIONS**

---

## 1. Feasibility Assessment

| Module | Feasibility | Backend-Supported Filters | Required States & Governance Controls |
| :--- | :--- | :--- | :--- |
| **Profile Tabs** (`UniversityProfilePage.tsx`) | **Already Implemented** | `institution_id` | Already renders `Fees` (`scope=all`) and `Scholarships` tabs with `CaveatList` & `ProvenanceNote` |
| **Dedicated `/scholarships` Page** | **Feasible with Conditions** | `institution_id`, `scholarship_type`, `page` | Must not include fake `q` or `availability_status` backend filters; must display `VERIFY_SCHOLARSHIP_DEADLINE` & `SCHOLARSHIP_AVAILABILITY_UNKNOWN` caveats honestly; requires `Skeleton`, `EmptyState`, `ErrorState`, `Pagination` |
| **Dedicated `/fees` Page** | **Feasible with Conditions** | `scope`, `institution_id`, `offering_id`, `currency`, `page` | Must not include fake `q` or `program_id` backend filters; must not compute total sums across components; must clearly separate `current` vs `historical` vs `undated_uncertain` (`HISTORICAL_OR_UNDATED_FEE`) |

---

## 2. Reusable Assets & Gaps

- **Reusable Components:** `Card`, `Badge`, `Select`, `Input`, `Button`, `Pagination`, `Breadcrumbs`, `Modal`, `Skeleton`, `EmptyState`, `ErrorState`, `CaveatList`, `ProvenanceNote`, `formatCurrency`.
- **Hooks & Schemas Needed for Implementation Phase:**
  - `feeSearchSchema` and `scholarshipSearchSchema` in `frontend/src/schemas/search.ts`.
  - `useFeesQuery` and `useScholarshipsQuery` in `frontend/src/hooks/usePublicQueries.ts`.
  - Route entries in `frontend/src/routes/router.tsx` (`/scholarships` replacing placeholder, and optional `/fees` route if authorized).

---

## 3. Conditions for Authorization

1. Implement only backend-supported filters (`scope`, `institution_id`, `offering_id`, `currency` for Fees; `institution_id`, `scholarship_type` for Scholarships).
2. Do not calculate or display unverified "Total Fee" sums across fee components.
3. Do not invent scholarship deadlines, numeric award amounts, or "open" statuses when `availability_status` is `'unknown'`.

**Stopping after Phase 1 for human review.**
