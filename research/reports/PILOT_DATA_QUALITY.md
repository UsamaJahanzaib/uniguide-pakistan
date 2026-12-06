# Stage 3 — Pilot Data Quality & Gaps Report

**Date:** 2026-12-01  
**Scope:** Validation, FK integrity, stale-date flags, and technical/access gaps across `P01`–`P20`.

---

## 1. Automated Validation & Integrity Results

Verified via `validate_stage3.py` after final compilation of all 20 pilot institutions:
- **Primary Key Uniqueness:** 100% unique across all 6 normalized CSVs (`3,152` programs, `3,152` offerings, `182` eligibility rules, `61` admission cycles, `793` fee schedules, `226` scholarships).
- **Foreign Key Integrity:** `0` invalid `institution_id`, `0` invalid `campus_id`, `0` invalid `program_id`, `0` invalid `offering_id`.
- **Duplicate Program Offerings (`P16`–`P20`):** `0` duplicate `(official_title, campus_name)` pairs after deduplicating Riphah (`P17`) cross-unit listings.
- **Provenance Completeness:** `0` rows missing `source_url` across eligibility, admissions, fees, and scholarships.

---

## 2. Access Blocks, Outages & Coverage Gaps (Requiring Manual Verification)

| Pilot ID | Institution | Issue Type | Exact Impact | Required Action |
|---|---|---|---|---|
| **P20** | MUET Jamshoro | **Cloudflare 403 Block** | All `*.muet.edu.pk` origins (`www`, `admissions`, `qec`, `oric`) returned HTTP 403 Cloudflare challenge on `2026-12-01`. Per anti-bypass rules, Cloudflare was not bypassed. `80` programs populated strictly from Stage 2 PEC/NCEAC/PCATP/HEC records; `0` live fees, admission cycles, eligibility rules, or scholarships. | Human researcher to inspect `admissions.muet.edu.pk` in a standard browser to capture Batch-26/27 fees, deadlines, eligibility, and SFAO scholarships. |
| **P06** | University of Balochistan | **Mid-session DNS Outage** | `uob.edu.pk` became unreachable (`ERR_NAME_NOT_RESOLVED`) after 4 core pages were captured. `82` programs, `3` eligibility rules, and `3` admission cycles captured, but `0` PKR fee rows retrieved (fee PDFs unreachable). | Re-fetch `BS Fee Structure Session 2026-2030.pdf` and `Notification/scholarship.php` once DNS stabilizes. |
| **P03** | NUST | **Main Domain Reset** | `www.nust.edu.pk`, `pgadmissions.nust.edu.pk`, and `campuslife.nust.edu.pk` returned `ERR_CONNECTION_RESET` / DNS errors. Covered via `ugadmissions.nust.edu.pk`, `phdadmission.nust.edu.pk`, and `nio.nust.edu.pk`. National MS/PhD PKR fee schedules and non-H12 constituent college pages remain a gap. | Manual check of national PG PKR fees & non-H12 college catalogs when `nust.edu.pk` responds. |
| **P11** | UAF Faisalabad | **Expired SSL Certs** | `admissions.uaf.edu.pk`, `postgraduate.uaf.edu.pk`, `eadm.uaf.edu.pk` returned `ERR_CERT_DATE_INVALID` on `2026-11-29`. Covered via `web.uaf.edu.pk` PDFs and MeritListsView. | Verify live portal status once SSL certificates are renewed. |
| **P16 / P19** | NUML / Air University | **Campus Attribution** | Main program catalogs/fee tables do not separate regional-campus program matrices; main catalog rows are mapped to `Main Campus Islamabad`. | Map regional-campus subsets (NUML 9 regional campuses; AU Kamra/Multan/Kharian/Karachi/Bahu) in Stage 4+ enrichment. |
| **P17** | Riphah | **Portal-Gated Details** | Per-program exact closing dates and detailed subject % criteria live on individual `/programs/detail/?p=<id>` pages and inside `admissions.riphah.edu.pk`. | Optional detail-page scrape for program-specific eligibility percentages. |

---

## 3. Stale-Date & Data-Quality Flags Observed

- **P01 (PU):** `scholarships.pu.edu.pk` displays 2022–2025 banners alongside current 2026-27 schemes (excluded stale schemes from active rows).
- **P02 (COMSATS):** Main carousel displays a stale "Fall 2026 Open" slide alongside the active Spring 2027 schedule.
- **P04 (QAU):** Graduate fee schedules (`MS CS/IT`, `MPhil`, `PhD`) on `qau.edu.pk/fees-structure/` still show Fall 2025 figures.
- **P09 (AKU):** `fee-structure-MEd.pdf` is still Academic Year `2023-24` (flagged stale); all other 19 fee PDFs are `2026-27` or `2027`.
- **P13 (SBBWU):** Hostel fee PDF (`Rs. 30,312/yr`) is from Dec 2023; 2026 hostel merit lists omit the updated PKR figure.
- **P15 (KIU):** KGS graduate schedule (`Spring 2025`) and KGS fee PDF (`FY-2025`) are stale relative to UG `Fall 2026 & Spring 2027` schedules.
- **P16 (NUML):** Foreign national fee schedule on `Fee_structure_1785734087.pdf` p.2 states `Effective From Spring-2024` (Pakistani fee table on p.1 is `Fall 2026`).
