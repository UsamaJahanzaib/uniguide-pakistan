# Stage 17.5 — Implementation Plan: Student Career Guidance Wizard & Recommendation UI

**Date:** 2026-12-05  
**Target Route:** `/career-guide` ([CareerGuidePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/CareerGuidePage.tsx))

---

## 1. Phase 0 Inspection Findings
- **Frontend Stack:** React + TypeScript + Vite + React Router (`appRouter`) + TanStack Query (`usePublicQueries.ts`) + Tailwind CSS (`tokens.css` / `globals.css`).
- **API Scope Isolation:** `publicApi.ts` switches between `/public` and `/preview` via `ENV.ENABLE_PREVIEW_MODE`.
- **Compare Integration:** `CompareContext.tsx` (`useCompareSelection`) manages up to `MAX_COMPARE_INSTITUTIONS = 3` universities in `sessionStorage` and renders the 3-column comparison matrix on `/compare`.
- **Live Stage 17.4 Backend Verified:**
  - `GET /api/v1/{scope}/career-guidance/qualifications` -> `10` qualifications, `10` subject groups, `7` canonical provinces.
  - `GET /api/v1/{scope}/career-guidance/degrees` -> `834` distinct degree titles in preview (`0` in empty published DB).
  - `POST /api/v1/{scope}/career-guidance/profile/validate` -> server-side marks/SSC/warning validation.
  - `POST /api/v1/{scope}/career-guidance/recommendations` -> deterministic `0..3` recommendations with `overall_status`, 10-dimension checks, provenance, and `excluded_candidates`.

---

## 2. Implementation Architecture
1. **Types & API Client:** Extend `frontend/src/types/api.ts`, `frontend/src/services/publicApi.ts`, and `frontend/src/hooks/usePublicQueries.ts` with Stage 17.4 Career Guidance endpoints.
2. **Entry Page (`CareerGuidePage.tsx`):** Preserve white + forest-green aesthetic, clearly state non-guarantee disclaimer, evidence limitations, and preview banner (when active), and provide a prominent **"Find My Universities"** CTA.
3. **6-Step Wizard (`CareerGuidanceWizard.tsx`):**
   - Step 1: Qualification (from backend `/qualifications`) + result status.
   - Step 2: Subject group (from backend), individual subjects, HSSC & optional SSC marks, A-Level IBCC equivalence, live percentage + validation.
   - Step 3: Desired degree (searchable backend `/degrees` + custom query).
   - Step 4: Sector, province (from backend), optional city, relocation toggle.
   - Step 5: Entry-test status (`taken` / `not taken or unknown` + name & score %).
   - Step 6: Review summary with step edit links & duplicate-submit guard.
4. **Results View (`CareerGuidanceResults.tsx`):** Render `0..3` recommendation cards with exact backend statuses (`ELIGIBLE`, `CONDITIONALLY_ELIGIBLE`, `INSUFFICIENT_INFORMATION`), 4 requirement lists, provenance/session metadata, non-guarantee disclaimer, excluded-university explanations, and **"Add to Compare"** integration with `/compare`.
5. **Verification:** `tsc -b && vite build`, isolated browser QA across desktop/tablet/mobile, and DB integrity verification.
