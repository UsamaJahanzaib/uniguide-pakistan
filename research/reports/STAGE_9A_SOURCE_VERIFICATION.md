# Stage 9A — Source Verification Audit (`STAGE_9A_SOURCE_VERIFICATION.md`)

**Date:** 2026-12-02  
**Target Database:** `uniguide_test_6b` (read-only inspection of imported provenance and verification metadata)

---

## 1. Official Source & Freshness Summary

| Institution | Official HEC Directory URL | Official Website | Retrieval Window (`programs` / `admissions` / `fees`) | Regulatory Bodies (`program_accreditations`) |
| --- | --- | --- | --- | --- |
| **NUST** | `https://www.hec.gov.pk/english/universities/Pages/Islamabad/National-University-of-Sciences--Technology.aspx` | `http://www.nust.edu.pk/` | `2026-11-27 15:53` – `22:51` | `NAEAC, NBEAC, NCEAC, PBC, PCATP, PEC, PMDC` |
| **AKU** | `https://www.hec.gov.pk/english/universities/Pages/Sindh/Aga-Khan-University.aspx` | `http://www.aku.edu/` | `2026-11-27 15:53` – `2026-11-29 20:00` | `AHPC, PMDC` |
| **UET Lahore** | `https://www.hec.gov.pk/english/universities/Pages/Punjab/University-of-Engineering-and-Technology.aspx` | `http://www.uet.edu.pk/` | `2026-11-27 15:53` – `2026-11-29 17:07` | `NAEAC, NCEAC, NTC, PCATP, PEC` |
| **UoB** | `https://www.hec.gov.pk/english/universities/Pages/Balochistan/University-of-Balochistan.aspx` | `http://www.uob.edu.pk` | `2026-11-27 15:53` – `2026-11-28 00:23` | `NACTE, NBEAC, NCEAC, PBC, PCP, PMDC` |
| **KIU** | `https://www.hec.gov.pk/english/universities/Pages/Gilgit%20Baltistan/Karakurum-International-University.aspx` | `http://www.kiu.edu.pk/` | `2026-11-27 15:53` – `2026-11-29 18:50` | `NACTE, NAEAC, NCEAC, NTC, PEC` |

---

## 2. Verified Facts vs Unresolved / Outdated Evidence

| Check | NUST | AKU | UET Lahore | UoB | KIU |
| --- | --- | --- | --- | --- | --- |
| Official HEC institution source URL | **PASS** | **PASS** | **PASS** | **PASS** | **PASS** |
| Programs `official_program_url` & `official_listed` | **PASS** (`128/128`) | **PASS** (`21/21`) | **PASS** (`235/235`) | **PASS** (`82/82`) | **PASS** (`101/101`) |
| Admissions `source_url` coverage | **PASS** (`6/6`) | **PASS** (`4/4`) | **PASS** (`4/4`) | **PASS** (`3/3`) | **PASS** (`4/4`) |
| Fees `source_url` & freshness | **PASS** (`2025-26`, `2026-27`) | **PASS WITH HISTORICAL** (`2023-24 (Stale)`, `2026-27`, `2027`) | **PASS** (`2026-27`, `Fall 2026`) | **FAIL** (`0` schedules) | **PASS WITH HISTORICAL** (`Spring & Fall 2025 (Stale)`, `Fall 2026 & Spring 2027`) |
| Professional accreditation (`program_accreditations`) | **PARTIAL** (`16` expired, `33` undated of `97`) | **PARTIAL** (`12/12` undated) | **PARTIAL** (`25` expired, `15` undated of `141`) | **PARTIAL** (`2` expired, `24` undated of `34`) | **PARTIAL** (`7` expired, `6` undated of `30`) |
| Scholarships availability | **UNRESOLVED** (`5/5` `is_ongoing=NULL`) | **UNRESOLVED** (`2/2` `is_ongoing=NULL`) | **UNRESOLVED** (`4/4` `is_ongoing=NULL`) | **UNRESOLVED** (`1/1` `is_ongoing=NULL`) | **UNRESOLVED** (`5/5` `is_ongoing=NULL`) |

---

## 3. Governance Rules Confirmed

- **HEC vs Professional Accreditation:** HEC `recognition_records` apply strictly to university/campus charter recognition and are never conflated with `program_accreditations` (`PEC`, `PMDC`, `NCEAC`, `PBC`, `PCATP`, `NBEAC`, `NAEAC`, `NACTE`, `NTC`, `PCP`, `AHPC`).
- **Historical vs Current:** Stale fee schedules (`2023-24 (Stale)` at AKU, `Spring & Fall 2025 (Stale)` at KIU) and `closed` admission cycles are explicitly separated by `session_end_year` and `admission_status`.
- **Live Re-Crawl:** Not re-fetched from external portals during this read-only audit (`NOT TESTED` for live portal delta since `2026-11-27`/`2026-11-29` retrieval).
