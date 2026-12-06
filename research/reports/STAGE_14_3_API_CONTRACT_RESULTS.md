# Stage 14.3 — API Contract Results

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Target:** Real FastAPI backend (`http://127.0.0.1:8000`, OpenAPI `30` paths / `30` operations)

---

## 1. Real Endpoint Verification Results

| Endpoint | HTTP Status | Observed Response | Frontend TypeScript Match |
| :--- | :--- | :--- | :--- |
| `GET /api/v1/health` | `200` | `{"status":"ok","database":"connected"}` | Matches `HealthResponse` |
| `GET /api/v1/ready` | `200` | `{"status":"ready","checks":{"database":"ok","redis":"ok"}}` | Matches `ReadinessResponse` |
| `GET /api/v1/public/universities` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` | Matches `PaginatedResponse<PublicUniversitySummary>` |
| `GET /api/v1/public/universities?q=NUST&sector=public&province=Punjab&city=Lahore&institution_type=university&sort=canonical_name&page=1&page_size=12` | `200` | `{"items":[],"total":0,"page":1,"page_size":12,"total_pages":0}` | Matches `UniversitySearchParams` & `PaginatedResponse` |
| `GET /api/v1/public/universities?sector=invalid` | `422` | FastAPI validation error (`Input should be 'public' or 'private'`) | Normalized by `NormalizedApiError` (`HTTP_422`); prevented by frontend Zod guard |
| `GET /api/v1/public/universities/nust` | `404` | `{"error":{"code":"NOT_FOUND","message":"Published university 'nust' not found","request_id":"...","details":[]}}` | Matches `ApiErrorEnvelope` -> `NormalizedApiError` |
| `GET /api/v1/public/programs` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` | Matches `PaginatedResponse<PublicProgramSummary>` |
| `GET /api/v1/public/offerings` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` | Matches `PaginatedResponse<PublicOfferingOut>` |
| `GET /api/v1/public/accreditations` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` | Matches `PaginatedResponse<PublicAccreditationOut>` |
| `GET /api/v1/public/admissions?scope=all` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` | Matches `PaginatedResponse<PublicAdmissionOut>` |
| `GET /api/v1/public/fees?scope=all` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` | Matches `PaginatedResponse<PublicFeeScheduleOut>` |
| `GET /api/v1/public/scholarships` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` | Matches `PaginatedResponse<PublicScholarshipOut>` |
| `GET /api/v1/admin/jobs` (unauthenticated) | `401` | `{"error":{"code":"UNAUTHORIZED","message":"Authentication required",...}}` | Auth control intact |
