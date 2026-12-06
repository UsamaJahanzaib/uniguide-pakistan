# Stage 14.4 — Architecture Review

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Scope:** Program Discovery (`/programs`), Program Detail (`/programs/:id`), Eligibility, Accreditation, and Database Count Reconciliation

---

## 1. Existing Frontend Architecture & Reusable Components

- **Routing (`frontend/src/routes/router.tsx`):**
  - `/programs` currently mounts `PlaceholderSectionPage`.
  - No `/programs/:id` route exists yet; Stage 14.4 will add `programs/:programId`.
- **Reusable UI & Governance Components:**
  - `SearchField`, `Select`, `Input`, `Button`, `Card`, `Badge`, `Pagination`, `Breadcrumbs`, `Tabs`, `Skeleton`, `LoadingState`, `EmptyState`, `ErrorState`.
  - `ProvenanceNote` and `CaveatList` (`frontend/src/components/governance/`).
- **Existing Query Hooks (`frontend/src/hooks/usePublicQueries.ts`):**
  - `useProgramsQuery` already exists; `useProgramDetailQuery` and `useProgramEligibilityQuery` have query keys in `publicQueryKeys` (`programDetail`, `eligibility`) and `publicApi` methods (`getProgramDetail`, `getProgramEligibility`), and need React Query hook wrappers added.
  - `programSearchSchema` (`frontend/src/schemas/search.ts:16-25`) already validates `q`, `institution_id`, `campus_id`, `level`, `mode`, `discipline_broad`, `page`, `page_size`.

---

## 2. Database Views & Relationship Constraints

- **Public Views (`published_*`):**
  - `published_programs`, `published_program_offerings`, `published_campuses`, `published_institutions`, `published_eligibility_rules`, `published_accreditations`.
- **Unresolved Campus Relationships:**
  - In `backend/app/repositories/public.py:302-321`, `published_program_offerings` explicitly preserves unresolved campus links:
    - `campus_id` is nullable (`uuid.UUID | None = None`).
    - `is_campus_unresolved: bool` triggers an `UNRESOLVED_CAMPUS` warning caveat (`"Campus '{raw_campus_name}' is not linked to an HEC-recognized campus."`).
    - The UI must **never** present an unresolved offering as a verified HEC-recognized campus link.
- **Catalog vs. Active Admissions:**
  - `published_programs` and `published_program_offerings` represent catalog entries, **not** open admission cycles.
  - Current vs. historical admissions live in `published_current_admissions` / `published_historical_admissions` (`GET /api/v1/public/admissions`).

---

## 3. Database Count Discrepancy Investigation (`30,404 / 17` vs. `30,486 / 24`)

Inspected `backend/alembic/versions/` and `uniguide_test_6b` (no data modified):
1. **Table Count (`17` vs `24`):**
   - `0001_stage6b_production_baseline.py` created **23** tables via `Base.metadata.create_all` (17 populated domain/ETL/source tables + empty lookup/session tables: `disciplines=0`, `institution_affiliations=0`, `institution_aliases=0`, `user_sessions=0`, plus `users` and `audit_events`).
   - `0004_stage8a_revision_staging.py` added the **24th** table: `entity_revisions` (`0` rows).
2. **Row Count (`30,404` vs `30,486`, delta `+82`):**
   - The `30,404` baseline counted the 17 populated domain/source/change-log tables (`accreditation_bodies=16`, `admission_cycles=61`, `campuses=500`, `change_log=1368`, `departments=726`, `eligibility_rules=182`, `fact_verifications=285`, `fee_components=2562`, `fee_schedules=793`, `institutions=285`, `program_accreditations=10788`, `program_offerings=3152`, `programs=2621`, `qualifications=4734`, `recognition_records=500`, `scholarships=226`, `sources=1605` = **`30,404`** rows).
   - Stage 8A / 10–13 backend auth and workflow tests seeded **`users` (`14` rows)** and generated **`audit_events` (`68` rows)**: `30,404 + 14 + 68 = 30,486` rows.
   - All `285` institutions remain `draft` and all `12` `published_*` views remain at `0` rows.
