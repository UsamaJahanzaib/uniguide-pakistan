# Stage 17.5 — Data Transparency Report

**Date:** 2026-12-05  
**Component:** [CareerGuidanceResults.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/career/CareerGuidanceResults.tsx)

---

## 1. Verification & Provenance Indicators
- **Reliability Badges (`deriveEvidenceReliability`):** Distinguishes `Verified`, `Historical Session`, `Stale Evidence` (`stale_open_claim`), `Undated` (`unknown_undated` or missing session), `Unavailable Source`, `Unverified / Structured Criteria Pending`, and `Unresolved Campus`.
- **Provenance Metadata:** Displays `academic_session`, `admission_status`, `Last Retrieved` (`retrieved_at`), `official_wording`, and external `Official Source` link (`source_url`) when available.
- **Preview vs. Public:** Development Preview Mode renders explicit banners on both the landing page and results view; production builds enforce `VITE_ENABLE_PREVIEW_MODE=false`.
