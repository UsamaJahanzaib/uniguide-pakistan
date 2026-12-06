# Stage 17.3 — Pilot Eligibility Evidence Report

**Date:** 2026-12-05  
**Scope:** 5 Pilot Institutions (`QAU`, `FAST-NUCES`, `COMSATS`, `UAF`, `UCP`) — Undergraduate / Career-Guidance Target Programs  
**Database Inspected (Read-Only):** `uniguide_test_6b`  
**Structured Manifest:** [STAGE_17_3_STRUCTURED_CRITERIA_MANIFEST.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_3_STRUCTURED_CRITERIA_MANIFEST.json)

---

## 1. Executive Summary

A read-only audit of `uniguide_test_6b` across the five pilot institutions identified **49 target undergraduate program entries** (`4` at QAU, `9` at FAST-NUCES, `12` at COMSATS, `7` at UAF, `17` at UCP). Across all five institutions in `uniguide_test_6b`, **every `eligibility_rules.structured_criteria` column is currently `NULL`** and all records remain in `publication_state = 'draft'`.

Cross-referencing existing DB `official_wording` against official `.edu.pk` admission pages revealed **four critical data-quality findings** that must be addressed before the Stage 17.2 recommendation engine relies on `eligibility_rules`:

1. **Institution-wide rules hide program-specific thresholds:** QAU (`9afb8dd8`), UAF (`524f3a8a`), and UCP (`bef91fef`) store a single `institution_or_level_wide` UG rule that misses PEC 60% engineering thresholds and computing Mathematics/deficiency requirements.
2. **Stale/under-specified DB thresholds vs official `.edu.pk` rules:**
   - **FAST-NUCES (`ce2ee93c`):** Lumps Engineering and Computing together at `HSSC >= 50%` (`50:40:10`), whereas `nu.edu.pk` explicitly requires **`SSC >= 60%, HSSC >= 60%` (Pre-Eng / ICS with Math+Physics) and `50% HSSC + 33% Test + 17% SSC`** for BS Civil, Computer, and Electrical Engineering.
   - **UAF (`524f3a8a`):** Stores `45.0%` institution-wide, whereas `uaf.edu.pk` specifies **`>= 50%` (550/1100)** (or `2.20/4.00` CGPA Pre-Agriculture) for BBA and BS CS/SE/AI/DS/IT, plus a 6-credit-hour Mathematics deficiency rule for non-Math applicants.
   - **UCP (`bef91fef`):** Stores `45.0%` generic UG, whereas `ucp.edu.pk` requires **`>= 50%`** for computing (`10:45:45`) and **`>= 60%`** for PEC engineering (`17:50:33`).
3. **Missing Engineering rule in COMSATS DB dump:** COMSATS has 23 BS rules in `uniguide_test_6b` (mostly unlinked `institution_or_level_wide`), but **none** encode the PEC `60%` HSSC + `33%` test rule for its 4 Engineering programs (`BS Civil`, `BS Computer`, `BS Electrical`, `BS Mechanical`).
4. **Catalog misclassification at UCP:** `M. Sc. Electrical Engineering` and `M. Sc. Mechanical Engineering` (duration `2.0` years) are tagged `level = 'undergraduate'` in `uniguide_test_6b`.

---

## 2. Institution-by-Institution Evidence Summary

### 2.1 Quaid-i-Azam University (QAU) — `6fcfc0cd-464a-5637-a069-263da43397ce`
- **Campuses:** Main Campus Islamabad (`verified_main_campus`)
- **Existing UG Rule:** `9afb8dd8-d6e6-4632-8297-839ad86b03f6` (`institution_or_level_wide`, `source_url`: `https://qau.edu.pk/message-from-the-admissions-office/`)
  - **Official wording:** *"Min 50% in HSSC (60% for Pharm-D); 30% SSC + 70% HSSC-I merit; USAT waived for Fall 2026."*
- **Target Programs (`4`):**
  - `BS Business Administration (BBA)` (`30b8f9c9-959d-46ba-8fa8-294859492570`) — `EXPLICIT_OFFICIAL_REQUIREMENT`: 50% HSSC, all streams, 30% SSC + 70% HSSC-I, USAT waived Fall 2026.
  - `BS Computer Science` (`bae90e16-342a-4af0-84d8-ae7988e36e53`), `BS Information Technology` (`7e82bc4a-7689-4c11-9e29-6607ebbc9ad9`), `BS Software Engineering` (`5df60af1-3e7a-41c0-8946-da6c405cd5bc`) — `NEEDS_MANUAL_VERIFICATION`: 50% HSSC and 30:70 merit verified, but QAU's departmental Mathematics prerequisite vs Pre-Medical deficiency policy is not explicit in DB rule `9afb8dd8`.

### 2.2 FAST-NUCES — `76bece51-c043-553e-b3ee-8f94108c82fe`
- **Campuses:** Islamabad Main, Lahore, Karachi, Peshawar, Chiniot, Multan (Multan valid up to June 30, 2028)
- **Existing UG Rules:**
  - `ce2ee93c-c616-410c-b7d0-5cef3bb2f883` (`https://www.nu.edu.pk/Admissions/EligibilityCriteria`): *"SSC >= 60%, HSSC >= 50% with Math; 50% Test + 40% HSSC + 10% SSC."*
  - `4a4a3ce2-b5c7-4d67-af12-b5753edae85c` (`https://www.nu.edu.pk/Admissions/EligibilityCriteria`): *"SSC >= 60%, HSSC >= 50%; 50% Test + 40% HSSC + 10% SSC."*
- **Target Programs (`9`):**
  - **Computing (`5`):** BS CS, BS SE, BS AI, BS DS, BS Cyber Security — `EXPLICIT_OFFICIAL_REQUIREMENT`: SSC `>= 60%`, HSSC `>= 50%` with Mathematics (Pre-Medical allowed with additional Mathematics), NU Test / SAT / NTS NAT-IE or NAT-ICS, `50:40:10`.
  - **Engineering (`3`):** BS Civil, BS Computer, BS Electrical Engineering — `EXPLICIT_OFFICIAL_REQUIREMENT` (via `nu.edu.pk`, correcting `ce2ee93c`): SSC `>= 60%`, HSSC `>= 60%` (Pre-Eng / ICS with Math+Physics), NU Test / SAT / NTS NAT-IE, `50% HSSC + 33% Test + 17% SSC`.
  - **Management (`1`):** Bachelor of Business Administration — `EXPLICIT_OFFICIAL_REQUIREMENT`: SSC `>= 60%`, HSSC `>= 50%` (any group), `50:40:10`.

### 2.3 COMSATS University Islamabad — `113b2d5c-090e-55be-a086-86c09abe309a`
- **Campuses:** Islamabad Main (plus virtual/online for BBA), Lahore, Wah, Abbottabad, Sahiwal, Attock, Vehari
- **Existing UG Rules:** 23 BS rules from `https://admissions.comsats.edu.pk/eligibility?pt=BS` (22 `institution_or_level_wide`, 1 offering-scoped `40474ea8`).
- **Target Programs (`12`):**
  - **Computing (`5`):** BS CS, BS SE, BS AI, BS DS, BS Cyber Security — `EXPLICIT_OFFICIAL_REQUIREMENT` (`15b84f69`): `>= 50%` HSSC with Mathematics OR Pre-Medical (non-credit Math deficiency in 1st year), NTS NAT / CUI CBT, `10:40:50`.
  - **Business & Interdisciplinary (`3`):**
    - `BS Business Administration` (`0276891f`): `>= 50%` Intermediate (any stream) + NTS NAT / CUI CBT.
    - `BS Economics with Data Science` (`0dd8dd3b`): `>= 50%` Intermediate / A-Levels (with or without Mathematics).
    - `BS Mathematics with Data Science` (`0d52c6ae`): `>= 50%` ICS / HSSC with Physics or Math (non-Math advised to complete deficiency Math in first two semesters).
  - **Engineering (`4`):** BS Civil, BS Computer, BS Electrical, BS Mechanical Engineering — `NEEDS_MANUAL_VERIFICATION`: PEC `60%` rule confirmed via `comsats.edu.pk` search (`>= 60%` HSSC Pre-Eng / ICS / DAE + `>= 33%` test), but omitted from DB `eligibility_rules` dump.

### 2.4 University of Agriculture, Faisalabad (UAF) — `498df844-afa7-53a3-88f7-97c7976e9822`
- **Campuses:** Main Campus Faisalabad, Burewala, Toba Tek Singh, Depalpur
- **Existing UG Rule:** `524f3a8a-3017-4268-954a-03a65edc5206` (`https://web.uaf.edu.pk/Contents/admissions/un/adm_overview.html`): *"30% Matric + 30% Inter-I + 40% UAF Entry Test."* (DB `minimum_marks_percent = 45.0`).
- **Target Programs (`7`):**
  - **Computing (`5`):** BS (Computer Science) [unified 2026-27: Generic, SE, IT, DS, AI], BS (AI), BS (DS), BS (IT), BS (SE) — `EXPLICIT_OFFICIAL_REQUIREMENT` (`uaf.edu.pk`): `>= 50%` (550/1100) or Pre-Agriculture `>= 2.20` CGPA; non-Math students complete 6 credit hours Math deficiency in first 2 semesters; UAF Entry Test; `30:30:40`. Note: DB lists both unified BS CS and separate BS AI/DS/IT/SE records.
  - **Business (`2`):** Bachelor of Business Administration (BBA), BBA (Agribusiness) — `EXPLICIT_OFFICIAL_REQUIREMENT` (`uaf.edu.pk`): `>= 50%` (550/1100) in FA/FSc/ICS/I.Com/A-Level or `>= 2.20` CGPA Pre-Agriculture + UAF Entry Test (`30:30:40`).

### 2.5 University of Central Punjab (UCP) — `9339d853-e25c-544e-9d9d-0d0038cf5af0`
- **Campuses:** Main Campus Lahore (`verified_main_campus`)
- **Existing UG Rule:** `bef91fef-e9c5-4e05-837a-cfe90c9f79c0` (`https://ucp.edu.pk/how-to-apply/`): *"Per UCP admissions eligibility rules."* (DB `minimum_marks_percent = 45.0`).
- **Target Programs (`17`):**
  - **Computing (`5`):** BS CS, BS SE, BS AI, BS DS, BS Cyber Security — `EXPLICIT_OFFICIAL_REQUIREMENT` (`ucp.edu.pk`): `>= 50%` HSSC (Pre-Medical/non-Math allowed with 6 cr-hr Math deficiency in 1st year), UCP Admission Test, `10% Matric + 45% Inter + 45% Test`.
  - **Engineering (`4`):** B.Sc. Civil, Computer, Electrical, Mechanical Engineering — `EXPLICIT_OFFICIAL_REQUIREMENT` (`ucp.edu.pk`): `>= 60%` HSSC/DAE (ICS requires 1st-sem Chemistry remedial; Pre-Medical up to 40% quota with 8-week condensed Math), UCP/PEC test, `17% Matric + 50% Inter + 33% Test`.
  - **Business (`1`):** BBA — `EXPLICIT_OFFICIAL_REQUIREMENT` (`ucp.edu.pk`): `>= 45%` (2nd division) in FA/FSc/I.Com + UCP Admission Test/Interview.
  - **Needs Verification (`5`):** `BBA – Post ADP` (2), `BS Computer Science - Post ADP` (1), `BS Economics with Data Science` (1), `BS Mathematics with Data Science` (1).
  - **Misclassified (`2`):** `M. Sc. Electrical Engineering`, `M. Sc. Mechanical Engineering` (`MISSING_INFORMATION` / `catalog_classification_error`).
