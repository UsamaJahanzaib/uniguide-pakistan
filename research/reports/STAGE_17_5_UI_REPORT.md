# Stage 17.5 — UI Report

**Date:** 2026-12-05  
**Implemented Files:**
- [CareerGuidePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/CareerGuidePage.tsx)
- [CareerGuidanceWizard.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/career/CareerGuidanceWizard.tsx)
- [CareerGuidanceResults.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/career/CareerGuidanceResults.tsx)

---

## 1. Implemented Screens & Components
1. **Career Guidance Entry Page (`/career-guide`):**
   - White background (`#FFFFFF`) and forest-green primary accents (`--color-primary`), matching the approved UniGuide design system.
   - Displays **Development Preview Mode Active** banner (when `ENV.ENABLE_PREVIEW_MODE` is enabled), **Eligibility vs. Admission Guarantee** non-guarantee disclaimer, 4-card overview, and prominent **"Find My Universities"** CTA.
2. **6-Step Accessible Wizard:**
   - **Step 1 (Qualification):** Loads all `10` backend qualifications + `result_status`.
   - **Step 2 (Subjects & Marks):** Loads `10` backend subject groups, optional individual subjects, HSSC marks + live percentage, optional SSC marks with cross-validation, and A-Level IBCC equivalence selector.
   - **Step 3 (Desired Degree):** Searchable catalog backed by `GET .../career-guidance/degrees` with offering counts and custom query fallback.
   - **Step 4 (Preferences):** `preferred_sector` (`both`, `public`, `private`), `preferred_province` (7 canonical provinces), optional `preferred_city`, and `willing_to_relocate` toggle.
   - **Step 5 (Entry Test):** `Not Taken Yet / Score Unknown` (explicitly treated as pending/conditional, never a pass) vs `Yes — I Have an Entry Test Score` (`name` + `0–100%`).
   - **Step 6 (Review & Submit):** Summary with per-section `Edit` links, server-side profile warnings, duplicate-submit prevention, and error banner.
3. **Recommendation Results & Compare Integration:**
   - Displays `0..3` distinct university cards with exact backend badges (`ELIGIBLE`, `CONDITIONALLY ELIGIBLE`, `INSUFFICIENT INFORMATION (UNVERIFIED)`, `INELIGIBLE`), transparent match score breakdown, 4 requirement buckets, official source link & academic session, next steps, non-guarantee disclaimer, excluded institutions list, and **"Add to Compare"** integration with `/compare`.
