# Stage 14.4 — Program Detail Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Route:** `/programs/:programId` (`frontend/src/pages/ProgramDetailPage.tsx`)

---

## 1. Implemented Sections & Governance Guarantees

1. **Program Header & Provenance:** Displays `official_title`, `award_title`, `level`, `mode`, `discipline_specific`/`discipline_broad`, `duration_years`, `credit_hours`, resolved University link, `CaveatList`, `ProvenanceNote`, and catalog-vs-admission notice.
2. **Campus Offerings:** Separates resolved HEC-recognized campuses (`verifiedCampus`) from unresolved offerings (`is_campus_unresolved: true` or `campus_id === null` -> `Campus Unresolved` badge + `UNRESOLVED_CAMPUS` caveat).
3. **Minimum Eligibility Criteria (`GET /public/programs/{id}/eligibility`):** Displays `eligibility_status` (`verified` / `unverified`), `scope_type`, `academic_session`, `applicant_qualification`, `minimum_marks_percent`, `minimum_grade`, `entry_test_name`, `entry_test_minimum`, `entry_test_weight_percent`, `official_wording`, and `ProvenanceNote`, paired with an explicit notice that minimum eligibility does not guarantee admission or reflect merit cutoffs.
4. **Professional Accreditation:** Displays `authority_acronym`, `publication_accreditation_tier`, `status_normalized`, validity dates/precision, `CaveatList` (`ACCREDITATION_UNDATED`), and `ProvenanceNote`, paired with an explicit notice separating council accreditation from university/campus recognition and warning against assuming undated records are currently valid.
