# Stage 17.2 — Final Report: Career Guidance Architecture (`STAGE_17_2_FINAL_REPORT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17.2 — Career Guidance & Personalized University Recommendation Architecture  
**Date:** 2026-12-05  
**Status:** **ARCHITECTURE COMPLETE — AWAITING AUTHORIZATION FOR IMPLEMENTATION**

---

## 1. Readiness Assessment (Grounded in `uniguide_test_6b`)

1. **What Can Be Implemented Immediately Using Existing Data:**
   - Program catalog discovery (`2,621` programs across `20` institutions with `discipline_broad` and `level`), campus resolution (`3,152` offerings), sector/province/city preference matching (`285` institutions), and numeric `minimum_marks_percent` checking (`123 / 182` eligibility rules) + `entry_test_name` flagging (`181 / 182`) — **in `development` preview mode**.
2. **What Requires New Structured Eligibility Data:**
   - Automated subject-group compatibility (`FSc Pre-Engineering` vs `FSc Pre-Medical` vs `ICS` vs `A-Level` vs `DAE`), because `eligibility_rules.structured_criteria` is currently unpopulated (`JSON null` in sampled rows) and `qualifications` (`4,734` rows) stores HEC MS/MPhil/PhD NOCs rather than applicant entry qualifications.
3. **What Requires Additional Official Research:**
   - `265 / 285` institutions currently have `0` programs and `266 / 285` have `0` eligibility rules; `59 / 182` existing rules lack `minimum_marks_percent`.
4. **What Requires Backend Changes:**
   - New read-only endpoints (`GET /qualifications`, `GET /degrees`, `POST /recommendations`) + `CareerGuidanceService` (deterministic eligibility + weighted ranking `v1.0.0`).
5. **What Requires Frontend Changes:**
   - 8-step `StudentProfileWizard` and `RecommendationResults` (up to 3 cards, deep-linking into `/compare?institutions=...`) on `/career-guide`.
6. **What Cannot Yet Be Reliably Recommended:**
   - Authoritative production recommendations (because all `285` institutions are `draft` and all `12` `published_*` views have `0` rows) and automated subject-group equivalence without manual verification.
7. **Recommended First Implementation Milestone:**
   - Structure `eligibility_rules.structured_criteria` for the `5` clean pilot institutions (`QAU`, `FAST-NUCES`, `COMSATS`, `UAF`, `UCP`) and implement Milestone 2 backend + Milestone 3 frontend wizard against preview/pilot data.

---

## 2. Database Integrity Verification

- `uniguide_test_6b` is **100% unchanged** (`24` tables, `30,486` rows, `285` `draft` institutions, `0` published rows).

---

## 3. Deliverables (`research/reports/`)

1. [STAGE_17_2_CAREER_GUIDANCE_PRODUCT_SPEC.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_2_CAREER_GUIDANCE_PRODUCT_SPEC.md)
2. [STAGE_17_2_STUDENT_WORKFLOW_UX.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_2_STUDENT_WORKFLOW_UX.md)
3. [STAGE_17_2_DATABASE_FIELD_MAPPING.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_2_DATABASE_FIELD_MAPPING.md)
4. [STAGE_17_2_RECOMMENDATION_ENGINE_ARCHITECTURE.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_2_RECOMMENDATION_ENGINE_ARCHITECTURE.md)
5. [STAGE_17_2_API_CONTRACTS.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_2_API_CONTRACTS.md)
6. [STAGE_17_2_DATA_GOVERNANCE_AND_PRIVACY.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_2_DATA_GOVERNANCE_AND_PRIVACY.md)
7. [STAGE_17_2_TEST_STRATEGY.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_2_TEST_STRATEGY.md)
8. [STAGE_17_2_IMPLEMENTATION_ROADMAP.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_2_IMPLEMENTATION_ROADMAP.md)
9. [STAGE_17_2_FINAL_REPORT.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_2_FINAL_REPORT.md)
