# HEC Directory Extraction Report (Stage 1 — Workstream A)

**Date:** 27 November 2026 (`+05:00`)  
**Primary Official Source:** [https://www.hec.gov.pk/english/universities/pages/recognised.aspx](https://www.hec.gov.pk/english/universities/pages/recognised.aspx)  
**Secondary Official Pages Checked:**
- [https://www.hec.gov.pk/Site/HEIs/default.aspx](https://www.hec.gov.pk/Site/HEIs/default.aspx) (meta-refresh redirect to `recognised.aspx`)
- [https://www.hec.gov.pk/english/universities/Pages/AJK/Illegal-DAIs.aspx](https://www.hec.gov.pk/english/universities/Pages/AJK/Illegal-DAIs.aspx) (linked as "Illegal Institutions" in HEC `GlobalNavigationSubMenu`; returned **HTTP 404**)
- [https://www.hec.gov.pk/english/universities/Pages/Foreign-Collaboration-Institutions.aspx](https://www.hec.gov.pk/english/universities/Pages/Foreign-Collaboration-Institutions.aspx) (archived as `foreign_collab.html` for reference; TNE / foreign collaboration institutions)
- All **285** linked HEC institution detail `.aspx` pages under `https://www.hec.gov.pk/english/universities/Pages/...`

**Status:** Extracted & Normalized (`NEEDS_REVIEW` — stopped for Stage 1 review)

---

## 1. Retrieval Timestamps & Evidence Inventory

| Artifact | Source URL | Retrieved At (`+05:00`) | Size (bytes) | SHA-256 |
|---|---|---|---:|---|
| `research/evidence/hec/recognised_browser_step20.png` | `recognised.aspx` (browser) | `2026-11-27T15:46:31+05:00` | 75,619 | `392CBE2788A0D6A7B8ADEF3405BC0CEEEF1022981CB9B0F0661ED341E78864FF` |
| `research/evidence/hec/recognised.html` | `recognised.aspx` (HTML) | `2026-11-27T15:53:20+05:00` | 645,658 | `23C9C76B4D76FFE07F8A7B7DD6505F0AB97DE316017F3D567952F14FD8BCB406` |
| `research/evidence/hec/UniversityFilters.js` | `UniversityFilters.js` | `2026-11-27T15:53:48+05:00` | 3,744 | `3CBEFA9976BC98F18CE23D1A3C53D0BF4F98DAC260984BC89D150D9535D8AD30` |
| `research/evidence/hec/foreign_collab.html` | `Foreign-Collaboration-Institutions.aspx` | `2026-11-27T15:57:50+05:00` | 173,598 | `2A893175E3E414184DB8110925F8D1739B7303FA68186DAA3755ECEC45AC021E` |
| `research/evidence/hec/detail_pages/*.html` | 285 linked `.aspx` pages | `2026-11-27T16:01:35+05:00` | 285 files | 284 HTTP `200`, 1 HTTP `401` |

### Browser vs. HTML Extraction Behavior
- The live browser subagent confirmed the directory title (`Universities Recognised Universities`), displayed count text **`Showing [8] out of 285 results`**, page size dropdown (`4`, `8`, `12`, `16`), filter dropdowns (`Sector`, `Chartered By`, `Discipline`, `Province`, `City`), and client-side SharePoint/Knockout scripts.
- After `domcontentloaded`, SharePoint background scripts/XHRs hung the browser tab (`OP_TIMEOUT` on subsequent DOM/pagination interactions).
- Direct inspection of `recognised.html` confirmed that **all 285 directory cards are server-rendered directly in the page DOM** inside `<li class='card card-info-listing line-content university-content-control'>` elements (client-side `paging.js` merely hides 277 cards and shows 8 at a time). All 285 cards were matched and verified (`285 == 285`).

---

## 2. Count & Pagination Reconciliation

| Metric | Displayed / Expected | Extracted | Variance | Explanation |
|---|---:|---:|---:|---|
| Directory cards on `recognised.aspx` | 285 (`Showing [8] out of 285 results`) | 285 | 0 | 100% of server-rendered cards extracted across all 36 virtual pages (`ceil(285 / 8)`) |
| Duplicate card names (case-insensitive) | 0 | 0 | 0 | All 285 directory card titles are unique |
| Duplicate detail URLs | 0 | 0 | 0 | All 285 detail URLs are unique |
| Linked detail pages fetched | 285 | 284 HTTP `200`, 1 HTTP `401` | -1 readable detail page | Card #211 (`The Sindh Institute of Physical Medicine and Rehabilitation, Karachi`, `SIPMR.aspx`) returned `401 UNAUTHORIZED` |

> **Critical Taxonomy Note:** These **285 directory results must NOT be described as "285 universities."** The HEC directory mixes chartered universities, degree-awarding institutions (DAIs), institutes, colleges, academies, and suspended/restricted entities (including 5 entries where HEC has suspended NOC or stopped/banned admissions).

---

## 3. Breakdown of Extracted Institutions (N = 285)

### 3.1 By Entity Classification (`institution_type`)
Per Stage 1 Rule 6, entries are classified conservatively:
- `university`: **226** (official HEC directory entry explicitly includes "University" in its statutory name)
- `classification_pending`: **59** (entries named Institute, College, School, or Academy — e.g., `Institute of Business Administration`, `Pakistan Institute of Engineering & Applied Sciences`, `Forman Christian College`, `Kinnaird College for Women`, `National College of Arts`, `Pakistan Military Academy`, `Pakistan Naval Academy`, `Health Services Academy`, etc. — because HEC's directory combines Universities and DAIs without exposing a statutory `University` vs `DAI` column)

### 3.2 By Sector & Chartering Authority
| Sector | Count |
|---|---:|
| `public` | 165 |
| `private` | 120 |
| **Total** | **285** |

| Chartering Authority (as published) | Count |
|---|---:|
| Government of Punjab | 93 |
| Government of Sindh | 78 |
| Government of Pakistan | 49 |
| Government of Khyber Pakhtunkhwa | 44 |
| Government of Balochistan | 12 |
| Government of AJK | 9 |
| **Total** | **285** |

### 3.3 By Province / Territory (`province_territory`)
| Province / Territory | Count |
|---|---:|
| `Punjab` | 105 |
| `Sindh` | 83 |
| `Khyber_Pakhtunkhwa` | 47 |
| `ICT` | 27 |
| `Balochistan` | 12 |
| `AJK` | 9 |
| `Gilgit_Baltistan` | 2 |
| **Total** | **285** |

### 3.4 By HEC Directory Discipline (`discipline_directory`)
| Discipline | Count |
|---|---:|
| General | 250 |
| Engineering & Technology | 17 |
| Medical | 9 |
| Arts & Design | 6 |
| Agriculture & Veterinary | 3 |
| **Total** | **285** |

### 3.5 Verification Status & Operational Status Distribution
- `verification_status`:
  - `official_listed`: **267**
  - `needs_review`: **18** (17 with HEC regulatory restrictions/bans/provisional NOCs/court-limited intake + 1 with `401` detail page)
- `operational_status`:
  - `active`: **280**
  - `suspended`: **5**

---

## 4. Regulatory Warnings, Suspensions, and Restrictions Found

Extracting the 285 linked HEC detail pages uncovered critical admission bans and NOC restrictions that **do not appear** on the main `recognised.aspx` directory cards (only `#54 Global Institute` carries a card-title warning):

### 4.1 Suspended / Admissions Stopped or Banned (`operational_status = suspended`, 5 entries)
1. **#13 Al-Khair University** — Detail Page Content: *"Admissions first banned from April 30, 2009 to October 17, 2011. Admissions in MS/M.Phil & PhD Programs banned from January 30, 2012. Admissions at all levels stopped again w.e.f. May 20, 2016 till date."*
2. **#54 Global Institute, Lahore** — Title & Detail Page: *"[HEC-NOC SUSPENDED] (ADMISSIONS HAVE BEEN STOPPED BY HEC FROM FALL 2016)"*.
3. **#163 Preston Institute of Management, Science & Technology** — Detail Page Content: *"-Admissions banned w.e.f. June 10, 2017 till date."*
4. **#164 Preston University, Karachi** — Detail Page Content: *"Admissions Banned w.e.f. October 05, 2016"*.
5. **#195 Sindh Institute of Management & Technology** — Detail Page Content: *"Admissions stopped from April 01,2026"*.

### 4.2 Scope-Limited, Date-Bound, Provisional, or Court-Directed Notices (`needs_review`, 12 additional entries)
- **#26 Benazir Bhutto Shaheed University of Technology & Skill Development, Khairpur Mirs** — *"HEC NOC granted provisionally for 6 months upto June, 2017"* (stale provisional note).
- **#40 Emaan Institute of Management & Sciences, Karachi** — *"Allowed undergraduate degree programs in the Departments of: ..."* (explicit program/effective-date list).
- **#43 Fatima Jinnah Medical University, Lahore** — *"NOC granted for MBBS and BDS programs"*.
- **#71 Hyderabad Institute for Technology & Management Sciences** — *"Admissions Allowed ONLY in BS (Computer Science) and BS (Software Engineering) w.e.f. Aug 02, 2024 to Fall 2024"* (expired intake window on HEC profile).
- **#79 Institute for Art and Culture** — *"Admissions in the following degree programs are allowed up till December 31, 2026..."*.
- **#97 Karachi Institute of Technology and Entrepreneurship (KITE), Karachi** — *"allowed to offer only undergraduate degree program in the department of Architecture w.e.f. 08-03-2021 to 31-12-2021"* (expired window).
- **#119 Metropolitan University Karachi** — High Court of Sindh Writ Petition No. 2753 of 2023 limits allowed undergraduate programs and maximum intake (40).
- **#165 Preston University, Kohat** — *"Admissions allowed only at main seat (Kohat) w.e.f. 18-10-2019 and Islamabad Campus w.e.f. 09-09-2020."*
- **#173 Rawalpindi Medical University** — *"Provisional NOC has been granted upto December 2020"* (stale provisional note).
- **#204 Thal University, Bhakkar** — *"Admission allowed in the following Departments up to June 2024 at Undergraduate level only..."* (expired window).
- **#210 The Shaikh Ayaz University, Shikarpur Sindh** — *"Intake allowed till December 31, 2024 in undergraduate programs..."* (expired window).
- **#252 University of Lakki Marwat** — *"allowed on campus admissions w.e.f. June 1, 2024 only. (Admissions Ban period was from 30-11-2022 to 31-05-2024)."*

### 4.3 Access / Metadata Discrepancies
- **#211 The Sindh Institute of Physical Medicine and Rehabilitation, Karachi** (`SIPMR.aspx`): returned **HTTP 401 UNAUTHORIZED**; marked `needs_review`.
- **#98 Karachi Metropolitan University, Karachi**: `Established Since` is blank on its HEC detail page (HTTP 200).
- **URL Path vs. Province Mismatches (3 entries):** `Aror University` (Province=`Sindh`, URL path `/Pages/Islamabad/...`), `National Excellence Institute (NEI), Rawalpindi` (`Punjab`, `/Pages/Islamabad/...`), and `National University of Medical Sciences` (`Punjab`, `/Pages/Islamabad/...`).
- **HEC Navigation Broken Link:** `Illegal Institutions` (`/Pages/AJK/Illegal-DAIs.aspx`) returned **HTTP 404**.

---

## 5. Output Files

- Raw extract: [`research/raw/hec_institutions_raw.csv`](../raw/hec_institutions_raw.csv) (285 rows)
- Normalized dataset: [`research/normalized/institutions.csv`](../normalized/institutions.csv) (285 rows)
- Conflicts & aliases: [`research/conflicts/HEC_DUPLICATES_AND_CONFLICTS.csv`](../conflicts/HEC_DUPLICATES_AND_CONFLICTS.csv)
- Saved evidence: `research/evidence/hec/recognised.html`, `research/evidence/hec/recognised_browser_step20.png`, `research/evidence/hec/detail_pages/` (285 files)

---

## 6. Remaining Gaps for Subsequent Review / Stages

1. Statutory charter verification for the **59** `classification_pending` institutions (University vs. DAI vs. Chartered College/Institute).
2. Confirmation of current status for institutions whose HEC detail pages show expired date windows (2017–2024) or provisional NOCs, plus manual check of `SIPMR.aspx` (401) and current HEC Illegal/Fake Institutions notice URL (since `/Pages/AJK/Illegal-DAIs.aspx` is 404).
3. Formal extraction and normalization of Transnational Education / Foreign Collaboration providers (`foreign_collab.html`) if included in Phase 2/Stage 2 scope.
