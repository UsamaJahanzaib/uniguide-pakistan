# Stage 14.7 — Comparison Feasibility & Product Decisions

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Final Verdict:** **READY WITH CONDITIONS**

---

## 1. Dimension-by-Dimension Feasibility

| Dimension | Feasible in v1? | Data Source | Restrictions & Governance Notes |
| :--- | :--- | :--- | :--- |
| **A. Institution Overview** | **Yes (Direct)** | `POST /public/compare` (`institution`) | Name, sector, province/city, type, `chartered_by`, `operational_status`, `verification_status`, `provenance`, `caveats` |
| **B. Campuses** | **Yes (Direct)** | `POST /public/compare` (`institution.campuses`) | Count only published campuses; list names, locations, `hec_recognition_status`, `publication_campus_label`, and campus caveats |
| **C. Programs & Offerings** | **Yes (Counts Direct; Details via `program_ids` or `/programs`)** | `POST /public/compare` (`program_counts_by_level`, `programs[]`) | Keep catalog `programs` separate from campus `offerings`; flag `is_campus_unresolved` (`UNRESOLVED_CAMPUS`) |
| **D. Eligibility** | **Conditional (Program-only)** | `GET /public/programs/{id}/eligibility` (when `program_ids` compared) | Never imply admission guarantee or compute merit |
| **E. Admissions** | **Yes (Counts Direct + Bounded Detail Fetch)** | `POST /public/compare` (`current_open_admissions_count`) + `GET /public/admissions?scope=all&institution_id=...` | Preserve all 6 `effective_admission_state` classifications and `STALE_ADMISSION`/`UNDATED_ADMISSION` caveats |
| **F. Fees** | **Yes (Counts Direct + Bounded Detail Fetch)** | `POST /public/compare` (`current_fee_schedules_count`) + `GET /public/fees?scope=all&institution_id=...` | **Never** sum components into totals; **never** equate different currencies (`PKR` vs `USD`) or historical vs current sessions |
| **G. Scholarships** | **Yes (Bounded Detail Fetch)** | `GET /public/scholarships?institution_id=...` | Preserve `availability_status` (`ongoing`, `closed_or_one_time`, `unknown`), `VERIFY_SCHOLARSHIP_DEADLINE`, `SCHOLARSHIP_AVAILABILITY_UNKNOWN`; never invent amounts/deadlines |
| **H. Recognition & Accreditation** | **Yes (Separate Dimensions)** | `institution.verification_status`, `campuses[].hec_recognition_status`, `GET /public/accreditations?institution_id=...` | Keep institution charter, campus HEC recognition, and program council accreditation strictly separate |

---

## 2. Evaluation of Key Product Decisions

1. **2, 3, or 4 Universities?** Support **2 to 4** universities (`CompareRequest.institution_ids` enforces `max_length=4`). Allow 1-university preview with a prompt to add a second for side-by-side comparison.
2. **URL Parameters?** Yes: `?institutions=uuid1,uuid2` (and optional `&programs=uuid1,uuid2`) validated via Zod so refresh, sharing, and back/forward work reliably.
3. **Add from Search & Profile?** Yes: provide a lightweight `CompareContext` + `"Add to Compare"` / `"In Compare"` toggle on `UniversitiesPage` and `UniversityProfilePage` (plus an inline selector on `/compare`).
4. **Excessive API Requests?** No: `POST /public/compare` fetches all core comparison data in **1** request; optional per-institution tabs/sections for Fees, Admissions, Scholarships, and Accreditations issue at most 1 cached React Query call per selected institution (`<= 4` universities), well below the `30/60` compare and `120/60` read rate limits.
5. **Unavailable / Unresolved / Historical Data:** Display explicit `"Not published / Unavailable"` cells (never `"None"` or a negative score), render `Badge` + `CaveatList` inline, and never compute rankings or scores.
6. **Accessibility:** Semantic `<table>` with `<th scope="col">` and `<th scope="row">`, keyboard-accessible add/remove buttons, `aria-live="polite"` status announcements when universities are added/removed, and stacked accessible cards on mobile.

---

## 3. First Release Scope vs. Deferred

- **Include in Stage 14.7 v1:** Up to 4-university side-by-side comparison across Overview, Campuses, Program Counts, Admissions (count + cycle states), Fees (count + itemized schedules without totals), Scholarships, and Accreditations, plus `"Add to Compare"` integration from `/universities` and `/universities/:slug`.
- **Defer to Future Backend/Frontend Stages:** Multi-program eligibility matrix inside `POST /public/compare`, `InstitutionAffiliation` / `Qualification` comparison (no public endpoints), and batch multi-institution query params on `/public/fees` / `/public/admissions`.
