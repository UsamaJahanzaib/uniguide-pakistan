# Stage 17.3 — Source Verification Report

**Date:** 2026-12-05  
**Verification Policy:** Only official institutional domains (`.edu.pk`) and statutory regulators (`hec.gov.pk`, `pec.org.pk`) are treated as authoritative. Third-party aggregator sites returned in search results were **excluded** from canonical `source_url` fields.

---

## 1. Authoritative Source Inventory

| Institution | DB `source_url` Observed | Live Official `.edu.pk` Sources Verified | Verification Outcome |
| :--- | :--- | :--- | :--- |
| **QAU** | `https://qau.edu.pk/message-from-the-admissions-office/` | `https://qau.edu.pk` | **Partial Match:** `50%` HSSC and `30:70` merit confirmed; BS CS/IT/SE subject & Pre-Med deficiency wording absent from DB rule `9afb8dd8` (`NEEDS_MANUAL_VERIFICATION`). |
| **FAST-NUCES** | `https://www.nu.edu.pk/Admissions/EligibilityCriteria`, `https://www.nu.edu.pk/Admissions/Schedule` | `https://nu.edu.pk` | **Discrepancy Found:** DB rule `ce2ee93c` merges Engineering & Computing at `50%` HSSC (`50:40:10`). Official `nu.edu.pk` separates PEC Engineering at **`60%` SSC, `60%` HSSC, `50:33:17`**. |
| **COMSATS** | `https://admissions.comsats.edu.pk/eligibility?pt=BS`, `https://www.comsats.edu.pk/comsats-admissions.aspx` | `https://admissions.comsats.edu.pk`, `https://comsats.edu.pk` | **Partial Gap:** Computing, BBA, Econ+DS, Math+DS rules (`50%`) match DB `official_wording`. PEC Engineering (`60%` HSSC + `33%` test) verified on `comsats.edu.pk` but **missing from DB dump**. |
| **UAF** | `https://web.uaf.edu.pk/Contents/admissions/un/adm_overview.html` | `https://www.uaf.edu.pk`, `https://uaf.edu.pk` | **Discrepancy Found:** DB rule `524f3a8a` stores `45.0%` institution-wide. Official `uaf.edu.pk` requires **`>= 50%` (550/1100)** (or `2.20` CGPA Pre-Agri) + 6 cr-hr Math deficiency for computing. |
| **UCP** | `https://ucp.edu.pk/how-to-apply/`, `https://admission.ucp.edu.pk/web/signin`, individual program URLs | `https://ucp.edu.pk` (program pages for CS, SE, AI, DS, Cyber, BBA, Civil/Comp/EE/Mech Eng) | **Discrepancy Found:** DB rule `bef91fef` stores `45.0%` generic UG. Official `ucp.edu.pk` program pages require **`50%`** (`10:45:45`) for computing and **`60%`** (`17:50:33`) for PEC engineering. |

---

## 2. Classification Breakdown (49 Target Program Entries)

| Classification | Count | Meaning for Recommendation Engine |
| :--- | :---: | :--- |
| `EXPLICIT_OFFICIAL_REQUIREMENT` | **35** | Official `.edu.pk` source explicitly states marks threshold, accepted streams, test requirement, and/or merit formula. Ready for two-person reviewer signoff. |
| `DERIVED_INTERPRETATION` | **0** | Avoided unverified inference; ambiguous items were escalated to `NEEDS_MANUAL_VERIFICATION`. |
| `NEEDS_MANUAL_VERIFICATION` | **12** | Official program-specific policy either missing from DB dump (COMSATS 4 Engineering programs), ambiguous in DB wording (QAU CS/IT/SE Math/Pre-Med), or specialized pathway (UCP 3 Post-ADP, 2 Econ/Math+DS). |
| `MISSING_INFORMATION` | **2** | UCP `M. Sc. Electrical Engineering` and `M. Sc. Mechanical Engineering` misclassified as `undergraduate` in DB. |

---

## 3. Governance & Audit Notes
- All 49 entries in `STAGE_17_3_STRUCTURED_CRITERIA_MANIFEST.json` retain `publication_state = 'draft'` in `uniguide_test_6b`.
- No third-party aggregators (`parhaikrlo.com`, `ilmkidunya.com`, `scholarbee.pk`, `scribd.com`, etc.) were used as canonical `source_url`s.
- Where `search_web` returned Vertex AI grounding redirect URLs, only the verified `.edu.pk` domain / DB-recorded `.edu.pk` URL was cited.
