# Stage 17.5 — Recommendation UI Report

**Date:** 2026-12-05  
**Component:** [CareerGuidanceResults.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/career/CareerGuidanceResults.tsx)

---

## 1. Card & Empty-State Implementation
- **Maximum 3 Distinct Universities:** Renders `0`, `1`, `2`, or `3` cards matching backend output without padding.
- **Institutional Identity:** University name, degree/program title, sector, campus name, city/province, and `alternative_campuses` when multiple campuses qualify.
- **Recommendation Explanation:** `selection_reasons`, `preference_matches`, `preference_mismatches`, and `Excluded Institutions` list.
- **Score Framing:** Explicitly titled **"Recommendation Match Score (Not Merit / Probability)"** with a plain-language explanation and 5-component breakdown (`eligibility_tier`, `program_match`, `location_match`, `sector_match`, `admission_freshness`).
- **Zero-Result State:** Explains why no universities qualified and offers 4 actionable next steps without relaxing student constraints automatically.
