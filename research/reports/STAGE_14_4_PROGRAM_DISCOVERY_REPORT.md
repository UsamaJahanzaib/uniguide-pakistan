# Stage 14.4 — Program Discovery Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Route:** `/programs` (`frontend/src/pages/ProgramsPage.tsx`)

---

## 1. Implemented Features & Governance Compliance

- **Backend-Supported Filters Only:** URL-synchronized search & filters (`q`, `institution_id`, `level`, `mode`, `discipline_broad`, `page`) validated via `programSearchSchema` (`frontend/src/schemas/search.ts`). No unsupported `province`/`city` filters or fabricated program categories were added.
- **University Context Resolution:** Resolves `institution_id` -> university name, slug, and location using `useUniversitiesQuery({ page: 1, page_size: 100 })` when available, without inventing missing institution or campus names.
- **States & Pagination:** Loading `Skeleton` cards, `EmptyState` with filter reset, `ErrorState` with retry, invalid-URL-parameter warning banner, and `Pagination` (`12` per page).
- **Catalog Boundary:** Explicitly states that catalog entries do not imply active admission cycles or HEC campus recognition.
