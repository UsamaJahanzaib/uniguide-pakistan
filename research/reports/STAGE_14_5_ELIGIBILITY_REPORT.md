# Stage 14.5 — Eligibility Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Endpoint:** `GET /api/v1/public/programs/{program_id}/eligibility`  
**Page:** `frontend/src/pages/ProgramDetailPage.tsx`

---

## 1. Eligibility Presentation

- Displays `eligibility_status` (`verified` | `unverified`) and `ELIGIBILITY_UNVERIFIED` warning caveat when unverified.
- Preserves `scope_type`, `academic_session`, `applicant_qualification`, `minimum_marks_percent`, `minimum_grade`, `entry_test_name`, `entry_test_minimum`, `entry_test_weight_percent`, `official_wording`, and `ProvenanceNote`.
- **Stage 14.5 Enhancement:** Added safe read-only rendering for `rule.structured_criteria` (JSONB dictionary, e.g., `required_subjects`, `minimum_cgpa_equivalency`) without inventing missing keys.
- Displays an explicit warning that minimum eligibility thresholds do not guarantee admission or reflect competitive merit cutoffs.
