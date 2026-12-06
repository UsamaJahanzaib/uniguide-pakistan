# Stage 14.7 — University Comparison Architecture Review

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Scope:** Phase 1 Read-Only Inspection — University Comparison

---

## 1. Existing Backend Models & Public Views

| Domain | SQLAlchemy Model | Published View(s) | Key Governance Columns |
| :--- | :--- | :--- | :--- |
| Institutions | `Institution` (`backend/app/models/institutions.py:13-38`) | `published_institutions` | `sector`, `institution_type`, `operational_status`, `verification_status`, `chartered_by`, `detail_source_url`, `retrieved_at` |
| Campuses | `Campus` (`institutions.py:54-79`) | `published_campuses` | `campus_type`, `campus_record_origin`, `hec_recognition_status`, `operational_status`, `is_main_campus`, `publication_campus_label` |
| Programs & Offerings | `Program`, `ProgramOffering` (`academics.py:21-78`) | `published_programs`, `published_program_offerings` | `level`, `mode`, `duration_years`, `credit_hours`, `campus_id` (nullable), `campus_resolution_status` |
| Eligibility | `EligibilityRule` (`academics.py:81-105`) | `published_eligibility_rules` | `scope_type`, `minimum_marks_percent`, `minimum_grade`, `entry_test_*`, `official_wording`, `structured_criteria` |
| Admissions | `AdmissionCycle` (`academics.py:108-127`) | `published_current_admissions`, `published_historical_admissions` | `admission_status`, `application_open_date`, `application_deadline_date`, `test_date` |
| Fees | `FeeSchedule`, `FeeComponent` (`academics.py:130-165`) | `published_current_fee_schedules`, `published_historical_fee_schedules`, `published_fee_components` | `currency`, `billing_basis`, `is_session_dated`, `session_start_year`, `session_end_year`, `is_refundable` |
| Scholarships | `Scholarship` (`academics.py:168-184`) | `published_scholarships` | `scholarship_type`, `coverage_description`, `is_ongoing` (nullable) |
| Regulatory | `ProgramAccreditation`, `AccreditationBody`, `RecognitionRecord` (`regulatory.py:13-90`) | `published_accreditations` | `authority_acronym`, `status_normalized`, `valid_from_date`, `valid_to_date`, `validity_precision` |

**Unexposed Models:** `InstitutionAffiliation` (`institutions.py:95-116`), `Qualification` (`regulatory.py:55-82`), and raw `RecognitionRecord` (`regulatory.py:85-90`) have no standalone public API endpoints.

---

## 2. Existing Frontend Architecture

- **Routing & Navigation:** `/compare` is already registered in `MAIN_NAV_ITEMS` (`frontend/src/constants/navigation.ts:10`) and `frontend/src/routes/router.tsx` (currently `PlaceholderSectionPage`).
- **API & Query Layer:**
  - `publicApi.compare(body)` (`frontend/src/services/publicApi.ts:81-84`) calls `POST /api/v1/public/compare`.
  - `useCompareMutation()` (`frontend/src/hooks/usePublicQueries.ts`) wraps `publicApi.compare`.
  - `CompareRequest`, `CompareResponse`, `ComparedInstitutionItem`, `ComparedProgramItem` are already typed in `frontend/src/types/api.ts:208-228`.
- **Reusable UI Primitives:** `Table` (`frontend/src/components/ui/Table.tsx:9-44` with `overflow-x-auto`), `Card`, `Badge`, `Select`, `Button`, `Breadcrumbs`, `Skeleton`, `EmptyState`, `ErrorState`, `CaveatList`, `ProvenanceNote`.

---

## 3. Recommended Comparison Architecture

- **Selection State:** Sync selected institution UUIDs (`?institutions=uuid1,uuid2`, max `4`) and optional program UUIDs (`&programs=uuid1,uuid2`, max `4`) in URL search params, backed by a lightweight `CompareContext` (using `sessionStorage`) so users can also add/remove universities from `UniversitiesPage` and `UniversityProfilePage` and navigate directly to `/compare?institutions=...`.
- **Data Fetching:** Use a React Query `useCompareQuery` (or `useQuery` keyed on sorted `institution_ids` + `program_ids`) calling `POST /api/v1/public/compare` (1 request for up to 4 institutions + 4 programs), supplemented only when needed by cached per-institution queries (`useInstitutionAdmissionsQuery`, `useInstitutionFeesQuery`, `useInstitutionScholarshipsQuery`, `useInstitutionAccreditationsQuery`).
- **Responsive Presentation:** Horizontal `overflow-x-auto` comparison table on Desktop/Tablet with clear row headers, and stacked per-dimension comparison cards on Mobile (`<768px`).
