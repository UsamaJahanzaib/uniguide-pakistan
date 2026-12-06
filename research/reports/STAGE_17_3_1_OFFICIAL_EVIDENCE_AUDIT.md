# Stage 17.3.1 — Official Evidence Audit

**Date:** 2026-12-05  
**Policy:** Direct verification of `.edu.pk` pages only. Search snippets and third-party aggregators are **never** accepted as standalone authorization evidence.

---

## 1. Direct Source Verification Matrix

| Institution | URL Audited | HTTP / Method | Exact Page Title | Date / Session on Page | Scope | Audit Status / Flags |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **FAST-NUCES** | `https://www.nu.edu.pk/Admissions/EligibilityCriteria` | `200` (`urllib`) | `Eligibility Criteria` | `Last Updated on: 10-Aug-2026` | Program-group (Eng vs Computing vs BBA) | **VERIFIED** — Verbatim rules captured for all 3 UG groups. |
| **UAF** | `https://web.uaf.edu.pk/Contents/admissions/un/adm_overview.html` | `200` (`urllib`) | `University of Agriculture, Faisalabad, Pakistan -> Undergraduate Admissions` | `Undergraduate Admissions 2026-27` / `Winter Semester 2026-27` | Hub / Index page | **AMBIGUOUS / INDEX ONLY** — Does not print `45%` vs `50%` or Math deficiency inline; linked prospectus PDF required. |
| **COMSATS** | `https://admissions.comsats.edu.pk/eligibility?pt=BS` | `200` (`browser` SPA) | `COMSATS Admission Portal` | **Undated** (`© 2026`; no Fall/Spring session) | Program-specific (24 listed BS programs) | **PARTIAL / UNDATED** — Verbatim `50%` rules verified for CS, SE, AI, DS, Cyber, BBA; **4 PEC Engineering programs absent**. |
| **UCP** | `https://ucp.edu.pk/faculty-of-information-technology-and-computer-science/programmes/undergraduate/bs-cs-2/` | `200` (`browser`; `403` to `urllib`) | `BS (CS) - University of Central Punjab` | **Undated** | Program-specific | **VERIFIED (UNDATED)** — Verbatim `50%` + 6 cr-hr Math deficiency + UCP Admission Test. |
| **UCP** | `https://ucp.edu.pk/faculty-of-engineering/programmes-2/undergraduate/b-sc-electrical-engineering/` | `200` (`browser`) | `B. Sc Electrical Engineering - University of Central Punjab` | **Undated** | Program-specific | **VERIFIED (UNDATED)** — Verbatim `60%` + Pre-Med 40% quota + ICS Chem remedial. |
| **UCP** | `https://ucp.edu.pk/faculty-of-engineering/programmes-2/postgraduate/m-sc-electrical-engineering/` & `.../m-sc-mechanical-engineering-2/` | `200` (`browser`) | `M. Sc Electrical Engineering - ...` / `M. Sc Mechanical Engineering - ...` | **Undated** | Program-specific (Postgraduate) | **VERIFIED** — Both under `/postgraduate/`, require `>= 2.00 CGPA` + Graduate Admission Committee interview. |
| **QAU** | `https://qau.edu.pk/message-from-the-admissions-office/` | **Timed out** (`urllib`) | — | DB records `Fall 2026` (`2026-27`) | Institution-wide + session-specific | **LIVE TIMEOUT** — DB-recorded wording retained; departmental CS/IT/SE subject rules unverified. |

---

## 2. Key Audit Conclusions
1. **No conflicting official `.edu.pk` sources** were observed; all discrepancies are between **stale/generic DB rows** and **more specific official `.edu.pk` pages**, or **missing program entries** (COMSATS Engineering on `admissions.comsats.edu.pk`).
2. **Undated pages flagged:** UCP program pages and `admissions.comsats.edu.pk/eligibility?pt=BS` do not display an explicit admission cycle label on the eligibility page itself.
3. **WAF / SPA barriers documented:** `ucp.edu.pk` blocks `urllib` (`403 Forbidden`) and `admissions.comsats.edu.pk` requires JS execution; browser-based verification resolved both cleanly.
