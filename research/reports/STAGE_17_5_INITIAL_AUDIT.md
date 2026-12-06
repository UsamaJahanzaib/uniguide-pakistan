# Stage 17.5 — Initial Audit

**Date:** 2026-12-05  
**Audited Baseline:** Stage 17.4.5 (`PASS`), `uniguide_test_6b` & `uniguide_preview_dev` (`25` tables, `30,487` total rows, `285` `draft`, `0` `published`).

---

## 1. What Already Exists and Works
- **Backend Engine (Stage 17.4 / 17.4.3 / 17.4.5):**
  - `GET /api/v1/{scope}/career-guidance/qualifications` (`10` qualifications, `10` subject groups, `7` provinces).
  - `GET /api/v1/{scope}/career-guidance/degrees` (`834` preview degrees).
  - `POST /api/v1/{scope}/career-guidance/profile/validate` and `POST /api/v1/{scope}/career-guidance/recommendations` returning `0..3` distinct universities, `dimension_checks` (10 dimensions), `score_breakdown`, `excluded_candidates`, and `rule_metadata` with provenance.
- **Wizard & Results Skeleton:**
  - `CareerGuidePage.tsx`, `CareerGuidanceWizard.tsx` (6-step wizard with state persistence via `initialProfile`), and `CareerGuidanceResults.tsx` (summary buckets, score breakdown, `/universities/:slug`, `/programs/:id`, and `Add to Compare`).
- **Comparison Matrix (`ComparePage.tsx`):**
  - Supports 2–3 universities (`MAX_COMPARE_INSTITUTIONS = 3`), searchable dropdown, 3-column aligned comparison table, and `CompareTray`.

---

## 2. Gaps Identified for Stage 17.5 Completion
1. **Detailed 10-Dimension Eligibility Table (`CareerGuidanceResults.tsx`):**
   - Currently renders summary string lists (`satisfied_requirements`, etc.) rather than the structured per-dimension table (`Requirement name`, `Student's supplied info`, `Documented requirement`, `Evaluation status` badge `SATISFIED` / `NOT_SATISFIED` / `UNKNOWN` / `NOT_APPLICABLE` / `CONDITIONAL`, and `Explanation`) from `rec.dimension_checks`.
2. **Data Verification & Transparency Panel (`CareerGuidanceResults.tsx`):**
   - Needs explicit display of `provenance.retrieved_at` (last retrieved/verified date), `provenance.provenance_status`, explicit **Verified / Historical / Stale / Undated / Unavailable / Unresolved** status badges, and explicit warning when `admission_status` is `stale_open_claim` / `unknown_undated` or `academic_session` is historical/missing.
3. **Recommendation Score Framing (`CareerGuidanceResults.tsx`):**
   - Label explicitly as **"Recommendation Match Score (Not Admission Probability or Merit)"** and explain what it measures.
4. **Fixed `CompareTray` Bottom Overlap (`CareerGuidePage.tsx`):**
   - Add bottom spacing (`pb-24`) when `CompareTray` is active so the fixed tray does not overlap the wizard action bar.
