# Stage 17.5 — Student Journey Report

**Date:** 2026-12-05  
**Route:** `/career-guide` ([CareerGuidePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/CareerGuidePage.tsx))

---

## 1. Complete 13-Step Student Journey Verified
1. Student opens `/career-guide`, reviews eligibility-vs-admission-guarantee disclaimer and Development Preview banner (when active), and clicks **Find My Universities**.
2. **Step 1 (Qualification):** Selects from all 10 backend-provided qualifications (`FSc Pre-Eng`, `FSc Pre-Med`, `ICS`, `FA`, `I.Com`, `A-Level`, `DAE`, etc.) and result status.
3. **Step 2 (Subjects & Marks):** Selects subject group, optional individual subjects, HSSC marks, optional SSC marks, and A-Level IBCC equivalence; invalid marks (`1200/1100`) are blocked before advancing.
4. **Step 3 (Desired Degree):** Searches live catalog degrees (`GET .../career-guidance/degrees`) and selects intended degree.
5. **Step 4 (Preferences):** Sets public/private preference, province, city, and relocation opt-in (default `false`).
6. **Step 5 (Entry Test):** Specifies test taken + score or `Not Taken Yet / Score Unknown` (never treated as a pass).
7. **Step 6 (Review & Submit):** Reviews summary with per-section `Edit` links (`savedProfile` persisted across `Results -> Edit Profile`), validates server-side, and submits to `POST .../recommendations`.
8. **Results -> Profile / Compare:** Inspects up to 3 recommendations, 10-dimension eligibility table, data reliability badges, navigates to `/universities/:slug` or `/programs/:id`, and adds up to 3 universities to `/compare`.
