# Stage 17.3 — Recommendation Readiness Matrix

**Date:** 2026-12-05  
**Target:** Stage 17.2 Career Guidance & Personalized University Recommendation Engine (Pilot Milestone)

---

## 1. Institution-Level Readiness Summary

| Institution | Target Programs | Explicit Ready | Needs Manual Verification | Misclassified / Excluded | Blockers Before Engine Integration |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **QAU** | 4 | 1 (`BBA`) | 3 (`CS`, `IT`, `SE`) | 0 | Verify QAU departmental Mathematics / Pre-Medical policy for CS/IT/SE. |
| **FAST-NUCES** | 9 | 9 | 0 | 0 | Split DB rule `ce2ee93c` into Computing (`50% HSSC, 50:40:10`) vs PEC Engineering (`60% HSSC, 50:33:17`). |
| **COMSATS** | 12 | 8 | 4 (`Civil`, `Computer`, `EE`, `Mech`) | 0 | Link existing `institution_or_level_wide` BS rules to `program_id`/`offering_id`; ingest missing PEC `60%` Engineering rule. |
| **UAF** | 7 | 7 | 0 | 0 | Update DB `45%` institution-wide placeholder to `50%` for BBA & Computing; reconcile unified BS CS (`29367e79`) vs separate AI/DS/IT/SE records. |
| **UCP** | 17 | 10 | 5 (3 Post-ADP, 2 Econ/Math+DS) | 2 (`M. Sc.` tagged UG) | Replace generic `45%` rule `bef91fef` with program-group rules (`50%` Computing, `60%` Eng, `45%` BBA); reclassify `M. Sc.` programs to `postgraduate`. |
| **TOTAL** | **49** | **35** | **12** | **2** | — |

---

## 2. Program-Group Readiness Matrix

| Program Group | Readiness Status | Key Engine Matching Fields Available | Remaining Caveats |
| :--- | :--- | :--- | :--- |
| **BS Computer Science / SE / AI / DS / Cyber / IT** | **High (FAST, COMSATS, UAF, UCP Ready; QAU Partial)** | `min_hssc_percentage` (50%), `min_ssc_percentage` (60% FAST only), `pre_medical_allowed` (`true` + deficiency Math at FAST/COMSATS/UAF/UCP), `accepted_tests`, `merit_formula` | QAU Pre-Medical policy needs manual confirmation; UAF unified vs standalone CS/SE/AI/DS/IT catalog duplication. |
| **BS / B.Sc. Engineering (Civil, Computer, EE, Mech)** | **Medium (FAST & UCP Ready; COMSATS Blocked on DB Ingestion)** | `min_hssc_percentage` (60%), `required_subjects` (Math, Physics, Chemistry), `pre_medical_allowed` (`false` at FAST/COMSATS; `true` up to 40% quota w/ 8-wk Math at UCP), `dae_allowed`, `merit_formula` (`17:50:33`) | FAST DB `ce2ee93c` must be split; COMSATS PEC `60%` rule missing from `uniguide_test_6b`. |
| **BBA / Business Administration** | **High (All 5 Pilots Ready)** | `min_hssc_percentage` (50% QAU/FAST/COMSATS/UAF; 45% UCP), `accepted_streams` (all HSSC groups), `accepted_tests`, `merit_formula` | UCP `BBA – Post ADP` requires separate `ADP (14-year)` pathway filter. |
| **Interdisciplinary & Lateral (Post-ADP, Econ/Math+DS)** | **Low–Medium (COMSATS Ready; UCP Needs Verification)** | COMSATS `0dd8dd3b` / `0d52c6ae` explicit; UCP Post-ADP flagged `post_adp_pathway = true` | Exclude `post_adp_pathway = true` from HSSC student queries unless student selects ADP background. |

---

## 3. Recommended Pre-Implementation Gate
Before writing `structured_criteria` into PostgreSQL or enabling live recommendations:
1. Reviewer signs off on the **35 `EXPLICIT_OFFICIAL_REQUIREMENT` entries** in `STAGE_17_3_STRUCTURED_CRITERIA_MANIFEST.json`.
2. Resolve the **3 QAU computing subject-rule questions** and ingest **COMSATS's 4 PEC Engineering rules**.
3. Exclude `M. Sc. Electrical Engineering` (`9974a3ff`) and `M. Sc. Mechanical Engineering` (`c52e7afa`) at UCP from UG queries.
