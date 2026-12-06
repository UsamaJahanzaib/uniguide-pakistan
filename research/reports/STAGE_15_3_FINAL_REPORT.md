# Stage 15.3 — Final Report: Full Dataset Preview Mode (`STAGE_15_3_FINAL_REPORT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.3 — Full Dataset Preview Mode  
**Date:** 2026-12-05  
**Status:** **COMPLETE — DEVELOPMENT PREVIEW LIVE**

---

## 1. Preview Dataset Counts (`uniguide_preview_dev`, `preview_*` Views)

| Entity | Preview Count | Excluded / Notes |
| :--- | :---: | :--- |
| Institutions (`preview_institutions`) | **285** | `0` excluded (`267` `official_listed`/`active`, `13` `needs_review`/`active`, `5` `needs_review`/`suspended`) |
| Campuses (`preview_campuses`) | **500** | `0` excluded (preserves `260` `unverified_placeholder`, `125` `recognized`, `20` `documented_stage3_main_campus`, etc.) |
| Programs (`preview_programs`) | **2,621** | `0` excluded (across `20` deep-researched institutions) |
| Offerings (`preview_program_offerings`) | **3,152** | `0` excluded (preserves `20` `unresolved_campus` with `campus_id IS NULL`) |
| Eligibility Rules (`preview_eligibility_rules`) | **182** | `0` excluded |
| Accreditations (`preview_accreditations`) | **10,788** | `0` excluded (preserves `605` `needs_review`, `42` `expired`, and undated cautions) |
| Admission Cycles | **61** | `13` `preview_current_admissions` + `48` `preview_historical_admissions` (stale open claims isolated from current) |
| Fee Schedules | **793** | `786` `preview_current_fee_schedules` + `7` `preview_historical_fee_schedules` (`2,562` `preview_fee_components`) |
| Scholarships (`preview_scholarships`) | **226** | `0` excluded (preserves `ongoing`, `closed_or_one_time`, `unknown`) |

---

## 2. Implemented Preview Routes & Frontend Integration

- **Backend (`/api/v1/preview/*`):** `/universities`, `/universities/{slug}`, `/universities/{slug}/campuses`, `/campuses/{campus_id}`, `/programs`, `/programs/{program_id}`, `/offerings`, `/programs/{program_id}/eligibility`, `/admissions`, `/fees`, `/scholarships`, `/accreditations`, `/compare`.
- **Frontend (`VITE_ENABLE_PREVIEW_MODE=true`):** Routes `publicApi` through `/preview/*` and displays the persistent banner `"DEVELOPMENT PREVIEW — Data includes draft, unverified, historical and incomplete records. This is not official published university information."` across all routes.

---

## 3. Automated & Browser Test Results

- **Backend `pytest` (`test_stage10_11_unit.py` + `test_stage15_3_preview.py`):** **9/9 passed** (`3.12s`).
- **Frontend:** `typecheck` pass, `lint` pass, `vite build` pass (`5.58s`), `node --test` **32/32 passed** (`0` failed, `0` skipped).
- **Browser MCP (`1280x800`, `768x1024`, `390x844`):** All routes, 6 university profile tabs, all 7 province filters, program details/eligibility, admissions, fees, scholarships, and 4-way compare passed with **`0` console errors, `0` failed requests, `0` broken images, and `0px` horizontal overflow**.
- **Design Observations for Next Stage (Redesign):** Preview-mode copy still says `"published institutions"`/`"published programs"`, raw underscore province enums (`Khyber_Pakhtunkhwa`, `Gilgit_Baltistan`) appear in cards/compare, and minor wrapping occurs on short scholarship titles / Tablet `Clear All`.

---

## 4. Database Integrity & Security Isolation

- **Source DB (`uniguide_test_6b`):** `100%` unchanged (`24` tables, `30,486` rows, `285` `draft` institutions, `0` published rows, `14` inactive users, `68` audit events).
- **Isolation:** `/api/v1/public/universities` still returns `0` rows (`200 {"items":[],"total":0,...}`); preview is disabled by default, rejected in production, and runs under `uniguide_public_ro`.

---

## 5. Exact Commands to Restart the Development Preview Environment

1. **PostgreSQL (`55432`) & Redis (`6379`):** Start local PostgreSQL (with `uniguide_test_6b` and `uniguide_preview_dev`) and Redis on `6379`.
2. **Backend (`backend/`):**
   ```powershell
   $env:APP_ENV = "development"
   $env:DATABASE_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_test_6b"
   $env:ENABLE_PREVIEW_MODE = "true"
   $env:PREVIEW_DATABASE_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_preview_dev"
   $env:RATE_LIMIT_STORAGE_URL = "redis://127.0.0.1:6379/0"
   python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
3. **Frontend (`frontend/`):**
   ```powershell
   $env:VITE_ENABLE_PREVIEW_MODE = "true"
   .\node_modules\.bin\vite.cmd --port 3000
   ```
4. **Open in Browser:** `http://localhost:3000/`

---

## 6. Deliverables (`research/reports/`)

- [STAGE_15_3_ARCHITECTURE_ASSESSMENT.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_15_3_ARCHITECTURE_ASSESSMENT.md)
- [STAGE_15_3_PREVIEW_DATA_RECONCILIATION.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_15_3_PREVIEW_DATA_RECONCILIATION.md)
- [STAGE_15_3_PREVIEW_API_IMPLEMENTATION.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_15_3_PREVIEW_API_IMPLEMENTATION.md)
- [STAGE_15_3_FRONTEND_INTEGRATION.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_15_3_FRONTEND_INTEGRATION.md)
- [STAGE_15_3_BROWSER_QA_REPORT.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_15_3_BROWSER_QA_REPORT.md)
- [STAGE_15_3_SECURITY_AND_ISOLATION_AUDIT.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_15_3_SECURITY_AND_ISOLATION_AUDIT.md)
- [STAGE_15_3_DATABASE_INTEGRITY.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_15_3_DATABASE_INTEGRITY.md)
- [STAGE_15_3_FINAL_REPORT.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_15_3_FINAL_REPORT.md)
