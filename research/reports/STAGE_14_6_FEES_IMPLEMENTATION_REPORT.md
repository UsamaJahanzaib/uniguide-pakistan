# Stage 14.6 — Fees Implementation Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Implemented Modules:** `frontend/src/pages/FeesPage.tsx`, `frontend/src/pages/UniversityProfilePage.tsx` (Fees tab), `frontend/src/schemas/search.ts` (`feeSearchSchema`), `frontend/src/hooks/usePublicQueries.ts` (`useFeesQuery`), `frontend/src/routes/router.tsx` (`/fees`), `frontend/src/constants/navigation.ts`

---

## 1. Implemented Functionality

- **Dedicated `/fees` Page (`FeesPage.tsx`):**
  - URL-synchronized filters validated by `feeSearchSchema`: `scope` (`current` | `historical` | `all`), `institution_id`, `offering_id` (UUID), `currency` (`PKR` | `USD`), and `page`.
  - Invalid URL parameter warning banner with reset; loading skeletons, `EmptyState`, `ErrorState`, and `Pagination`.
  - Freshness badges clearly separating `Current Session` (`is_current`), `historical`, and `Undated / Uncertain` (`undated_uncertain`), preserving `HISTORICAL_OR_UNDATED_FEE` warning caveats.
  - Itemized fee components (`component_type`, `is_refundable`, `formatCurrency`) and `View Schedule Details` `Modal` with `ProvenanceNote` and `CaveatList`.
  - **Strict Governance Compliance:** No total fee sums are calculated or displayed; no recurring/one-time inference or estimated status is added.
- **University Profile Fees Tab (`UniversityProfilePage.tsx`):**
  - Aligned freshness badges (`hec_recognized` for current, `unverified` for `undated_uncertain`, `historical` for historical) with `CaveatList` and `ProvenanceNote`.
