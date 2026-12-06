# Stage 14.5 — Admissions Discovery Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Route:** `/admissions` (`frontend/src/pages/AdmissionsPage.tsx`)

---

## 1. Implemented Features & Governance Compliance

- **Strict Backend-Supported Filters (`admissionSearchSchema`):**
  - URL-synchronized filters limited strictly to `scope` (`current` | `historical` | `all`), `institution_id`, and `page`. Unsupported filters (`q`, `program_id`, `province`, `city`, `level`, `academic_session`) were intentionally omitted.
- **All 6 Backend Admission States Preserved:**
  - `currently_open` -> `Currently Open`
  - `upcoming` -> `Upcoming`
  - `closed` -> `Closed`
  - `stale_open_claim` -> `Stale Open Claim` (+ `STALE_ADMISSION` caveat)
  - `unknown_undated` -> `Unknown / Undated` (+ `UNDATED_ADMISSION` caveat)
  - `not_announced_or_stale` -> `Not Announced / Stale`
- **Event & Date Discipline:**
  - Displays `application_open_date`, `application_deadline_date`, and `test_date` (`Not stated` when `null`).
  - Explicitly states that merit-list announcement dates and fee-submission deadlines are not exposed by the current API schema.
- **Admission Details Modal:**
  - Opens an accessible `Modal` (`role="dialog"`, `Escape` and backdrop dismissal, focus return to trigger) showing institution, offering link status, dates, explicit non-availability of merit-list/fee-submission dates, `CaveatList`, and `ProvenanceNote`.
