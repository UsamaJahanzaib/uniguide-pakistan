# Stage 17.3 — Recommendation Engine Pilot Test Cases

**Date:** 2026-12-05  
**Source Manifest:** [STAGE_17_3_STRUCTURED_CRITERIA_MANIFEST.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_3_STRUCTURED_CRITERIA_MANIFEST.json)

---

## 1. Student Persona Test Cases (Deterministic Eligibility Evaluation)

| Case ID | Student Profile | Target Programs Tested | Expected Engine Verdict | Reason / Criteria Triggered |
| :--- | :--- | :--- | :--- | :--- |
| **TC-01** | **FSc Pre-Engineering:** SSC `78%`, HSSC `72%`, Math + Physics + Chem, Entry Test Ready | FAST BS CS, COMSATS BS SE, UAF BS CS, UCP BS AI, FAST BS EE | **ELIGIBLE** (all 5) | Meets `>= 60%` SSC & `>= 50%` HSSC (computing) and `>= 60%` HSSC + Math/Physics (PEC Engineering). |
| **TC-02** | **FSc Pre-Medical (Computing Focus):** SSC `82%`, HSSC `68%`, Biology + Physics + Chem (no Math) | FAST BS CS, COMSATS BS CS, UAF BS AI, UCP BS SE, QAU BS CS | **CONDITIONAL_ELIGIBLE** (FAST, COMSATS, UAF, UCP); **UNVERIFIED_WARNING** (QAU CS) | FAST/COMSATS/UAF/UCP allow Pre-Medical with mandatory Math deficiency courses (`deficiency_courses != null`). QAU CS requires manual verification. |
| **TC-03** | **FSc Pre-Medical (PEC Engineering):** SSC `80%`, HSSC `65%`, no Math | FAST BS Electrical Engineering, UCP B.Sc. Electrical Engineering | **INELIGIBLE** (FAST EE); **CONDITIONAL_ELIGIBLE** (UCP EE, 40% quota + 8-wk Math) | FAST requires Math+Physics (`pre_medical_allowed = false`); UCP allows Pre-Medical up to 40% intake with 8-week condensed Math. |
| **TC-04** | **ICS Borderline SSC:** SSC `55%`, HSSC `62%`, Math + Physics + CS | FAST BS CS vs COMSATS BS CS vs UCP BS CS | **INELIGIBLE** (FAST BS CS); **ELIGIBLE** (COMSATS & UCP BS CS) | FAST strictly requires `min_ssc_percentage = 60.0` (`55% < 60%`). COMSATS & UCP have no 60% SSC floor. |
| **TC-05** | **FA / I.Com (Non-Science):** SSC `60%`, HSSC `52%`, no Math/Physics | UCP BBA, QAU BBA, COMSATS BBA, UAF BBA, FAST BBA, UCP BS CS | **ELIGIBLE** (all 5 BBA); **INELIGIBLE / DEFICIENCY** (CS) | All 5 BBA programs accept FA/I.Com (`>= 45%` UCP, `>= 50%` others + SSC `>= 60%` at FAST). |
| **TC-06** | **Low HSSC (`47%`):** SSC `65%`, HSSC `47%`, I.Com | UCP BBA vs COMSATS BBA vs UAF BBA | **ELIGIBLE** (UCP BBA); **INELIGIBLE** (COMSATS & UAF BBA) | UCP BBA minimum is `45%`; COMSATS & UAF require `>= 50%`. |
| **TC-07** | **A-Levels (Pending IBCC Equivalence):** A-Level Grades `BBC`, no IBCC certificate yet | All 5 Pilots | **CONDITIONAL_ELIGIBLE (IBCC Equivalence Required)** | `ibcc_equivalence_required = true` across all HSSC-level entries. |
| **TC-08** | **DAE Electrical (`64%`):** 3-year DAE Electrical Tech | UCP B.Sc. Electrical Engineering, COMSATS BS EE | **ELIGIBLE** (UCP EE); **NEEDS_MANUAL_VERIFICATION** (COMSATS EE) | UCP explicitly sets `dae_allowed = true` (`>= 60%`); COMSATS EE rule awaits DB ingestion. |
| **TC-09** | **HSSC Student Filtering Lateral/Misclassified Programs:** SSC `75%`, HSSC `70%` | UCP `BS Computer Science - Post ADP`, UCP `M. Sc. Electrical Engineering` | **EXCLUDED** from HSSC recommendations | `post_adp_pathway = true` requires 14-year ADP; `M. Sc.` entries flagged `catalog_classification_error`. |
| **TC-10** | **QAU Fall 2026 Entry Test Waiver Check:** SSC `85%`, HSSC-I `80%`, no USAT | QAU BBA (`30b8f9c9`) | **ELIGIBLE** (No entry test required for Fall 2026) | DB rule `9afb8dd8` explicitly notes `USAT waived for Fall 2026` and `30% SSC + 70% HSSC-I` merit. |
