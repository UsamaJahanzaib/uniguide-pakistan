# Stage 14.5 — Backend Enhancement Proposals

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Status:** **PROPOSAL ONLY (Not Implemented in Stage 14.5)**

---

## 1. Purpose

Stage 14.5 Phase 1 inspection confirmed that `AdmissionCycle` (`backend/app/models/academics.py`) and `GET /api/v1/public/admissions` (`backend/app/api/v1/public.py`) do not currently model or filter several student-facing admission capabilities. Per Stage 14.5 constraints, no speculative schema changes were made. The following backward-compatible backend enhancements are proposed for a future backend stage:

1. **Merit-List Events (`admission_events` table / `merit_list_date`):**
   - **Need:** Pakistani universities publish 1st, 2nd, and 3rd merit lists on separate dates after application deadlines.
   - **Proposal:** Add an `admission_events` child table (`event_id`, `cycle_id`, `event_type` in `{'merit_list', 'fee_submission', 'interview', 'orientation'}`, `event_label`, `event_date`, `source_url`, `retrieved_at`, `publication_state`) exposed via a `published_admission_events` view and nested `events: list[PublicAdmissionEventOut]` on `PublicAdmissionOut`.
2. **Fee-Submission Deadlines:**
   - **Need:** Students must distinguish application closing dates from admitted-candidate fee-submission deadlines.
   - **Proposal:** Represent via `admission_events` (`event_type = 'fee_submission'`) so merit-list fee deadlines are never conflated with `application_deadline_date`.
3. **Admission Event History:**
   - **Need:** Preserve historical merit-list/fee-submission timelines for previous cycles so students can estimate typical annual schedules without treating historical dates as current.
   - **Proposal:** Include `is_current` / `academic_session` context on `published_admission_events` alongside `published_historical_admissions`.
4. **Program-Level Admission Search (`program_id` / `level` / `q` on `GET /api/v1/public/admissions`):**
   - **Need:** Currently `PublicAdmissionOut` exposes only `offering_id` (nullable), and `GET /public/admissions` cannot filter by `program_id`, `level`, or `q`.
   - **Proposal:** Join `published_program_offerings` and `published_programs` in `PublicRepository.list_admissions` to support optional `program_id`, `level`, and `q` (`cycle_name` / `program_title` `ILIKE`) filters.
5. **Geographic Admission Filters (`province`, `city` on `GET /api/v1/public/admissions`):**
   - **Need:** Students often search open admissions within a province or city.
   - **Proposal:** Join `published_institutions` (and `published_campuses` where offering campus is resolved) in `PublicRepository.list_admissions` to support optional `province` and `city` query parameters.
