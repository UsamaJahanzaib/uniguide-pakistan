# Stage 17.4.5 — Defect 03: Career Guidance Wizard State Persistence (`DEF-17.4.4-03`)

**Date:** 2026-12-05  
**Files Modified:** [CareerGuidePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/CareerGuidePage.tsx), [CareerGuidanceWizard.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/career/CareerGuidanceWizard.tsx)

---

## 1. Root Cause
Switching `mode` from `'wizard'` to `'results'` in `CareerGuidePage.tsx` unmounted `CareerGuidanceWizard`, discarding its local React `useState` values. Clicking `"Edit Profile"` remounted a fresh wizard with empty `preferredProvince` (`''`).

## 2. Fix Implemented
- Stored `savedProfile: StudentGuidanceProfile | null` in `CareerGuidePage.tsx`, passing `initialProfile={savedProfile}` to `CareerGuidanceWizard` and clearing it on `"Start Over"`.
- Initialized all `CareerGuidanceWizard` fields (`qualification`, `resultStatus`, `subjectGroup`, `subjects`, `obtainedMarks`, `totalMarks`, `includeSsc`, `sscObtained`, `sscTotal`, `ibccEquivalence`, `preferredDegree`, `preferredSector`, `preferredProvince`, `preferredCity`, `willingToRelocate`, `entryTestStatus`, `entryTestName`, `entryTestScore`) from `initialProfile`.

## 3. Browser MCP Verification
Verified at `http://localhost:3000/career-guide`:
- Selected `Sindh` / `Karachi`, submitted -> `FAST-NUCES Karachi` returned.
- Clicked `"Edit Profile"` and stepped through Steps 1–6 without re-selecting -> `Province: Sindh · City: Karachi · Relocate: No` persisted on Step 4 and Step 6 Review.
- Intentionally updated Province to `Punjab` / City to `Lahore` -> persisted on Step 6 Review (`0` console errors).
