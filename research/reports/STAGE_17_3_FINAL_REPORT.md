# Stage 17.3 — Final Report: Pilot Eligibility Evidence & Structured Criteria Preparation

**Date:** 2026-12-05  
**Status:** Complete (Read-Only Evidence & Governance Package Ready for Human Review)

---

## 1. Deliverables Produced

1. [STAGE_17_3_STRUCTURED_CRITERIA_MANIFEST.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_3_STRUCTURED_CRITERIA_MANIFEST.json) — Machine-readable manifest covering **49 target undergraduate program entries** across the 5 pilot institutions (`35` `EXPLICIT_OFFICIAL_REQUIREMENT`, `12` `NEEDS_MANUAL_VERIFICATION`, `2` `MISSING_INFORMATION`).
2. [STAGE_17_3_PILOT_ELIGIBILITY_EVIDENCE.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_3_PILOT_ELIGIBILITY_EVIDENCE.md) — Institution-by-institution synthesis of DB records vs official `.edu.pk` rules.
3. [STAGE_17_3_SOURCE_VERIFICATION_REPORT.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_3_SOURCE_VERIFICATION_REPORT.md) — Authoritative `.edu.pk` source audit and discrepancy log.
4. [STAGE_17_3_RECOMMENDATION_READINESS_MATRIX.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_3_RECOMMENDATION_READINESS_MATRIX.md) — Readiness matrix by institution and program group, plus pre-implementation gate.
5. [STAGE_17_3_TEST_CASES.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_3_TEST_CASES.md) — 10 deterministic student-persona test cases (`TC-01` through `TC-10`).

---

## 2. Key Findings & Corrections Required Before Stage 17.4 Implementation

- **No DB mutation performed:** `uniguide_test_6b` remains 100% untouched (`24` tables, `30,486` rows, `285` `draft` institutions, `0` published rows).
- **Four high-impact DB discrepancies discovered:**
  1. **FAST-NUCES (`ce2ee93c`):** DB merges Engineering & Computing at `50%` HSSC; `nu.edu.pk` requires `60%` HSSC + `60%` SSC (`50:33:17`) for PEC Engineering.
  2. **UAF (`524f3a8a`):** DB stores `45%` institution-wide; `uaf.edu.pk` requires `50%` (`550/1100`) for BBA & Computing + 6 cr-hr Math deficiency.
  3. **UCP (`bef91fef`):** DB stores `45%` generic UG; `ucp.edu.pk` requires `50%` (`10:45:45`) for Computing and `60%` (`17:50:33`) for PEC Engineering, and misclassifies two `M. Sc.` programs as `undergraduate`.
  4. **COMSATS:** DB contains 23 unlinked `50%` BS rules (`admissions.comsats.edu.pk/eligibility?pt=BS`) but omits the PEC `60%` Engineering rule.

---

## 3. Recommended Next Step
1. Review and approve [STAGE_17_3_STRUCTURED_CRITERIA_MANIFEST.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_3_STRUCTURED_CRITERIA_MANIFEST.json) via the two-person review workflow.
2. Resolve the 12 `NEEDS_MANUAL_VERIFICATION` items and reclassify the 2 misclassified UCP `M. Sc.` records before seeding `structured_criteria` in Stage 17.4.
