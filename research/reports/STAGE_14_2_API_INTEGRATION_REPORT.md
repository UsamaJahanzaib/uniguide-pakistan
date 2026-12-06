# Stage 14.2 — API Integration Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Scope:** Integration between Stage 14.2 public UI pages and `/api/v1/public/*` contract

---

## 1. Endpoints & Hooks Wired

| Page / Component | Hook (`usePublicQueries.ts`) | Backend Endpoint | Status |
| :--- | :--- | :--- | :--- |
| `UniversitiesPage` | `useUniversitiesQuery` | `GET /api/v1/public/universities` | Verified against synthetic fixture server |
| `UniversityProfilePage` (header & campuses) | `useUniversityDetailQuery` | `GET /api/v1/public/universities/{slug}` | Verified against synthetic fixture server |
| `UniversityProfilePage` (Programs tab) | `useProgramsQuery` | `GET /api/v1/public/programs?institution_id=...` | Verified against synthetic fixture server |
| `UniversityProfilePage` (Accreditations tab) | `useInstitutionAccreditationsQuery` | `GET /api/v1/public/accreditations?institution_id=...` | Verified against synthetic fixture server |
| `UniversityProfilePage` (Admissions tab) | `useInstitutionAdmissionsQuery` | `GET /api/v1/public/admissions?scope=all&institution_id=...` | Verified against synthetic fixture server |
| `UniversityProfilePage` (Fees tab) | `useInstitutionFeesQuery` | `GET /api/v1/public/fees?scope=all&institution_id=...` | Verified against synthetic fixture server |
| `UniversityProfilePage` (Scholarships tab) | `useInstitutionScholarshipsQuery` | `GET /api/v1/public/scholarships?institution_id=...` | Verified against synthetic fixture server |

---

## 2. Integration Environment & Conditions

- **Synthetic Fixture HTTP Server:** Because local PostgreSQL (`127.0.0.1:55432`) was offline and `fastapi`/`uvicorn` were not installed in system Python 3.12, live browser integration testing ran against an isolated synthetic HTTP fixture server (`http://127.0.0.1:8000`) implementing the exact `/api/v1/public/*` JSON contract, CORS headers, pagination, empty results, 404 responses, and 500 error envelopes.
- **Draft & Real Data Protection:** Zero draft records were published, zero admin endpoints were called from public pages, and zero backend/database files were modified.
- **Condition:** Live end-to-end verification against the real FastAPI + PostgreSQL (`uniguide_dev` with synthetic published fixtures) remains deferred until PostgreSQL and the backend Python environment are started.
