# Stage 17.3.1 — Discrepancy Reconciliation

**Date:** 2026-12-05  
**Database Inspected (Read-Only):** `uniguide_test_6b`  
**Correction Manifest:** [STAGE_17_3_1_CORRECTION_MANIFEST.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_17_3_1_CORRECTION_MANIFEST.json)

---

## 1. Reconciliation by Institution

### 1.1 FAST-NUCES (`76bece51-c043-553e-b3ee-8f94108c82fe`)
- **DB State:** `4` rules (`official_listed`, `draft`, `structured_criteria = null`). Rule `ce2ee93c-c616-410c-b7d0-5cef3bb2f883` (`2026-27`, `institution_or_level_wide`, `minimum_marks_percent = 50.0`) merges Engineering and Computing (`"SSC >= 60%, HSSC >= 50% with Math; 50% Test + 40% HSSC + 10% SSC."`). Rule `4a4a3ce2-b5c7-4d67-af12-b5753edae85c` covers BBA/Management (`50.0%`, any group, `50:40:10`).
- **Official Source (`https://www.nu.edu.pk/Admissions/EligibilityCriteria`, Last Updated `10-Aug-2026`, HTTP 200):**
  1. **BS Engineering (`Civil`, `Electrical`, `Computer Engineering`):** Requires **`SSC >= 60%`**, **`HSSC >= 60%`**, `Pre-Engg (Chemistry, Mathematics, Physics) OR ICS (Computer Science, Mathematics, Physics)`, Admission Test `FAST-NUCES / SAT / NTS NAT-IE`, and **`33% Test + 50% HSSC + 17% SSC`**. Pre-Medical is **not** listed under Engineering.
  2. **BS Computing (`AI`, `CS`, `Cyber Security`, `DS`, `SE`):** Requires **`SSC >= 60%`**, **`HSSC >= 50%`**, `Mathematics` (Pre-Medical allowed if passed/awaiting additional Maths), `FAST-NUCES / SAT / NTS NAT-IE / NAT-ICS`, and **`50% Test + 40% HSSC + 10% SSC`**.
  3. **BBA / Management:** Requires **`SSC >= 60%`**, **`HSSC >= 50%`**, `Courses studied: N.A`, and **`50% Test + 40% HSSC + 10% SSC`**.
- **Reconciliation Decision:** Split `ce2ee93c` cleanly into Engineering (`60%` HSSC, `33:50:17`) vs Computing (`50%` HSSC, `50:40:10`). All **9** proposals are `READY_FOR_HUMAN_REVIEW`.

### 1.2 University of Agriculture, Faisalabad (UAF) (`498df844-afa7-53a3-88f7-97c7976e9822`)
- **DB State:** `2` rules (`official_listed`, `draft`). UG rule `524f3a8a-3017-4268-954a-03a65edc5206` (`institution_or_level_wide`, `2026-27`) stores `minimum_marks_percent = 45.0`, `entry_test_minimum = 33.00`, `entry_test_weight_percent = 40.0`, `official_wording = "30% Matric + 30% Inter-I + 40% UAF Entry Test."`
- **Official Source Audit:** Direct HTTP 200 check of `https://web.uaf.edu.pk/Contents/admissions/un/adm_overview.html` confirmed it is an **index/hub page** (`Undergraduate Admissions 2026-27`) that does not print `45%` or `50%` inline. Search snippets on `uaf.edu.pk` indicate `50% (550/1100)` (or `2.20` CGPA Pre-Agriculture) for BS CS and BBA, plus `6 credit hours` Mathematics deficiency in the first two semesters for Pre-Medical computing applicants (not BBA).
- **Reconciliation Decision:** Because search snippets alone are insufficient under Stage 17.3.1 rules, all **7** UAF proposals (`45% -> 50%` and computing Math deficiency scope) are classified **`NEEDS_MORE_EVIDENCE`** pending direct retrieval of UAF's 2026-27 Undergraduate Advertisement/Prospectus PDF.

### 1.3 University of Central Punjab (UCP) (`9339d853-e25c-544e-9d9d-0d0038cf5af0`)
- **DB State:** `3` rules (`official_listed`, `draft`). UG rule `bef91fef-e9c5-4e05-837a-cfe90c9f79c0` (`institution_or_level_wide`, `2026-27`) stores `minimum_marks_percent = 45.0`, `official_wording = "Per UCP admissions eligibility rules."` Also, `M. Sc. Electrical Engineering` (`9974a3ff`) and `M. Sc. Mechanical Engineering` (`c52e7afa`) are stored with `level = 'undergraduate'`.
- **Official Source Audit (`https://ucp.edu.pk`, Direct Browser Verification):**
  - **BS Computer Science (`.../bs-cs-2/`):** Verbatim **`At least 50% marks in intermediate or equivalent with Mathematics`** + `06 credits` Math deficiency in first year for non-Math students + `UCP Admission Test`.
  - **B.Sc. Electrical Engineering (`.../b-sc-electrical-engineering/`):** Verbatim **`At least 60% marks in F.Sc. Pre-Engineering/Pre-Medical/ ICS with (Maths, Physics & Computer Science/Studies) A levels with (Maths, Physics & Chemistry)/DAE in Electrical/Electronic Technology or equivalent`**, `40%` seats for Pre-Medical (separate test after Math course), ICS `1st semester` Chemistry remedial, `UCP Admission Test`.
  - **M. Sc. Electrical & Mechanical Engineering (`.../postgraduate/m-sc-.../`):** Confirmed **postgraduate** (`>= 2.00/4.00 CGPA or 50%` in relevant engineering degree + `50%` UCP/GRE/HAT + `Graduate Admission Committee` interview).
- **Reconciliation Decision:** `BS CS`, `B.Sc. EE`, and both `M. Sc.` level reclassifications (`4` proposals) are `READY_FOR_HUMAN_REVIEW`; the remaining `7` UCP Computing/Engineering program pages (`403` to `urllib`, not yet opened in browser) are marked `NEEDS_MORE_EVIDENCE`.

### 1.4 COMSATS University Islamabad (`113b2d5c-090e-55be-a086-86c09abe309a`)
- **DB State:** `87` total rules (`23` BS rules from `admissions.comsats.edu.pk/eligibility?pt=BS`: `22` unlinked `institution_or_level_wide` at `50.0%`, `1` offering-specific `40474ea8` linked to `BS Statistics` Lahore `535ca7b6`). Zero `60%` PEC Engineering rules in DB.
- **Official Source Audit (`https://admissions.comsats.edu.pk/eligibility?pt=BS`, Direct Browser Verification):**
  - Portal lists **24 programs** and is **undated** (no Spring/Fall session label).
  - Verbatim `50%` rules confirmed for `BS CS`, `BS SE (Non Engineering)`, `BS AI`, `BS DS`, `BS Cyber Security` (Math OR Pre-Medical + valid test), and `BS Business Administration` (Intermediate >= 50% + valid test).
  - **`BS Electrical`, `BS Computer`, `BS Civil`, `BS Mechanical Engineering` are ABSENT from `admissions.comsats.edu.pk/eligibility?pt=BS`**, explaining their absence from the DB dump.
- **Reconciliation Decision:** `6` verified BS program-rule links are `READY_FOR_HUMAN_REVIEW` (at program level; **not** attached to individual offerings without campus verification); `4` PEC Engineering programs are `NEEDS_MORE_EVIDENCE`.

### 1.5 Quaid-i-Azam University (QAU) (`6fcfc0cd-464a-5637-a069-263da43397ce`)
- **DB State:** `4` rules (`official_listed`, `draft`). UG rule `9afb8dd8-d6e6-4632-8297-839ad86b03f6` (`2026-27`): `minimum_marks_percent = 50.0`, `"Min 50% in HSSC (60% for Pharm-D); 30% SSC + 70% HSSC-I merit; USAT waived for Fall 2026."`
- **Official Source Audit:** Live HTTP request to `https://qau.edu.pk/message-from-the-admissions-office/` timed out; DB-recorded wording remains authoritative for the Fall 2026 USAT waiver and 30:70 weighting.
- **Reconciliation Decision:** `BBA` (`CORR-QAU-BBA-01`) is `READY_FOR_HUMAN_REVIEW`; `BS CS`, `BS IT`, `BS SE` (`3` proposals) are `NEEDS_MORE_EVIDENCE` for departmental Mathematics / Pre-Medical deficiency rules.
