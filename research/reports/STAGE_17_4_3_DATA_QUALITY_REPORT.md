# Stage 17.4.3 — Data Quality Report (`uniguide_preview_dev`)

**Date:** 2026-12-05  
**Mode:** Read-Only Catalog Audit

---

## 1. Observed Catalog Metrics
- **Empty Program Titles:** `0`
- **Undergraduate Software Engineering Programs:** `18` across Pakistan (`Air University`, `COMSATS`, `FAST-NUCES`, `NUML`, `NUST`, `QAU`, `Riphah`, etc.)
- **Campuses Missing `city`:** `0`
- **Campuses Missing `province_territory`:** `0`
- **Offerings Missing `campus_id` (`is_campus_unresolved`):** `20` (now strictly excluded from location-filtered recommendations)
- **Offerings Where Campus Province != Institution HQ Province:** `371` (proving why campus-level geography is mandatory)
- **Eligibility `structured_criteria`:** `NULL` across all `182` rules (pending Stage 17.3.1 authorization; surfaced as `INSUFFICIENT_INFORMATION`).
- **UCP Misclassification (Previously Flagged in Stage 17.3.1):** `2` `M. Sc.` engineering programs remain tagged `level = 'undergraduate'` in `uniguide_preview_dev` pending human approval.
