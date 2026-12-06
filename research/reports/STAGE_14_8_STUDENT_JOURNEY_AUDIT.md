# Stage 14.8 — Student Journey Audit

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## Journey A: Discover a University
- **Completed:** `HomePage` search -> `/universities?q=...` -> filters (`sector`, `province`, `city`, `institution_type`, `sort`) -> `UniversityProfilePage` (`/universities/:slug`) -> `Campuses` tab.
- **Gaps / Risks:** `HomePage` lacks a direct discovery card for `Tuition & Fees` (`/fees`). When clicking `"About / Methodology"` from `HomePage`, students land on a Stage 14.1 placeholder.

## Journey B: Find a Degree Program
- **Completed:** `/programs` search (`q`, `institution_id`, `level`, `mode`, `discipline_broad`) -> `/programs/:programId` -> `Campus Offerings` (separating verified vs. `UNRESOLVED_CAMPUS`), `Minimum Eligibility Criteria`, and `Professional Accreditation`.
- **Gaps / Risks:** University filter dropdown & institution-name lookup on `/programs` fetch `useUniversitiesQuery({ page: 1, page_size: 100 })`, which will truncate once >100 real universities are published (target dataset: 285).

## Journey C: Explore Admissions
- **Completed:** `/admissions` (`scope=current|historical|all`, `institution_id`) -> all 6 backend states preserved -> `View Admission Details` `Modal` -> clear disclosure that merit-list and fee-submission dates are not in the API.
- **Gaps / Risks:** `PublicAdmissionOut` has nullable `offering_id` and no `program_id`/`q` filter; `Browse University Programs` links to `/programs?institution_id=...`, which is helpful, though direct program-to-admission filtering awaits backend enhancement.

## Journey D: Research Fees and Scholarships
- **Completed:** `/fees` (`scope`, `institution_id`, `offering_id`, `currency`) and `/scholarships` (`institution_id`, `scholarship_type`) + Profile tabs. Zero unsupported fee totals; `undated_uncertain` and `unknown` availability preserved.
- **Gaps / Risks:** `scholarship_type` is a free-text exact-match input because the backend does not expose an enum/list of distinct scholarship types, making discovery harder for students who do not know exact backend type strings.

## Journey E: Compare Universities
- **Completed:** Add from `/universities` and `/universities/:slug` -> `CompareTray` -> `/compare?institutions=uuid1,uuid2` -> 2–4 university side-by-side comparison -> 404 all-or-nothing recovery -> clear/remove.
- **Gaps / Risks:** If a user navigates with browser Back/Forward on `/programs`, `/fees`, or `/scholarships` while a local draft text input (`draftLevel`, `draftOfferingId`, `draftType`) differs from URL params, the local draft input does not re-sync to `URLSearchParams` on `popstate`.
