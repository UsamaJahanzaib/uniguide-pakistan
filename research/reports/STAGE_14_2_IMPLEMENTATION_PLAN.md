# Stage 14.2 — Implementation Plan

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Scope:** Public Website Foundation, University Discovery, University Profile, and Integration Verification

---

## Milestone 1 — Public Website Foundation (Homepage & Discovery Entry Points)
1. **Shared Governance Components (`frontend/src/components/governance/`):**
   - `ProvenanceNote.tsx`: Renders `ProvenanceRef` (`source_url`, `retrieved_at`, `provenance_status`) cleanly without inventing missing sources.
   - `CaveatList.tsx`: Renders `CaveatItem[]` using semantic warning/info styling so institution, campus, accreditation, admission, and fee caveats remain visible.
2. **Homepage (`frontend/src/pages/HomePage.tsx`):**
   - Credible national education hero with direct search bar (navigates to `/universities?q=...`).
   - Quick discovery entry cards for **Explore Universities** (`/universities`), **Browse Degrees** (`/programs`), **Compare Universities** (`/compare`), **Admissions** (`/admissions`), and **Scholarships** (`/scholarships`).
   - Clear data-governance & verification trust section explaining the 4-layer distinction (Institution Charter -> Campus Recognition -> Program Accreditation -> Current Admissions/Fees) without fabricating national statistics.
   - Update `/` in `src/routes/router.tsx` to render `HomePage`.

## Milestone 2 — University Discovery (`/universities`)
1. **URL-Synced Search & Filters (`frontend/src/pages/UniversitiesPage.tsx`):**
   - Search by name (`q`), `sector` (`public` / `private`), `province`, `city`, `institution_type`, and `sort` (`canonical_name` / `city`), synced to URL search params (`useSearchParams`) and validated against `universitySearchSchema`.
   - Connected to `useUniversitiesQuery` (`GET /api/v1/public/universities`).
2. **States & Governance:**
   - `Skeleton` loading grid, `EmptyState` with reset-filters action, `ErrorState` with retry button, and `Pagination`.
   - University cards showing canonical name, short name, sector/type, city & province, `has_classification_caveat` / `caveats`, `provenance` indicator, and link to `/universities/{slug}`.

## Milestone 3 — University Profile (`/universities/:slug`)
1. **Expand Query Hooks (`frontend/src/hooks/usePublicQueries.ts`):**
   - Add `useInstitutionProgramsQuery`, `useInstitutionAccreditationsQuery`, `useInstitutionAdmissionsQuery`, `useInstitutionFeesQuery`, `useInstitutionScholarshipsQuery`.
2. **Profile Page (`frontend/src/pages/UniversityProfilePage.tsx`):**
   - Route `/universities/:slug` in `src/routes/router.tsx` with `Breadcrumbs`.
   - Header card with institution name, `official_name_as_published`, sector, type, location, `chartered_by`, `operational_status`, `verification_status`, official website link, `ProvenanceNote`, and `CaveatList`.
   - Tabbed sections (`Tabs`) clearly separating:
     - **Overview & Campuses:** Campuses with `hec_recognition_status`, `publication_campus_label`, `is_main_campus`, and campus caveats (explicitly distinguishing institution vs. campus recognition).
     - **Programs:** Published programs with level, mode, duration, credit hours, and caveats.
     - **Accreditations:** Professional authority (`PEC`, `NCEAC`, `PMDC`, etc.), `publication_accreditation_tier`, validity precision/dates, and caveats.
     - **Admissions:** Current vs. historical admission cycles (`scope=all`), `effective_admission_state`, open/deadline/test dates, and caveats.
     - **Fees:** Current vs. historical fee schedules (`scope=all`), `fee_freshness_label`, billing basis, itemized `components` (`formatCurrency`), and caveats.
     - **Scholarships:** `availability_status`, `coverage_description`, `requires_portal_deadline_verification` notice, and caveats.

## Milestone 4 — Verification & Deliverables
1. Run `npm.cmd run typecheck`, `npm.cmd run lint`, `.\node_modules\.bin\tsc.cmd -b`, `npm.cmd run build`.
2. Run unit & contract tests (`node --test`).
3. Verify rendered Homepage, University Discovery (filters, pagination, empty, error), and University Profile in a real browser across Desktop, Tablet, and Mobile viewports.
4. Write all 6 required Stage 14.2 reports in `research/reports/`.
