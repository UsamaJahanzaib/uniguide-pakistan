# Stage 19 — National University Data Acquisition (Final Evidence-Coverage Report)

**Date:** 2026-12-06  
**Status:** **ALL `27` BATCHES (`265 / 265` INSTITUTIONS) EXECUTED** — Ready for human review & targeted browser/OCR follow-up on remaining `SOURCE_UNAVAILABLE` / `NEEDS_MANUAL_VERIFICATION` institutions.

---

## 1. Quantitative National Coverage Summary

| Metric | Pre-Stage 19 (`N=20`) | Stage 19 New (`N=265`) | Combined National (`N=285`) |
|---|---:|---:|---:|
| **Institutions Attempted** | 20 | **265** | **285 / 285 (`100%`)** |
| **`RESEARCHED_WITH_EVIDENCE`** | 20 | **101** | **121 (`42.5%`)** |
| **`PARTIAL_RESEARCH`** | 0 | **105** | **105 (`36.8%`)** |
| **`SOURCE_UNAVAILABLE`** | 0 | **38** | **38 (`13.3%`)** |
| **`NEEDS_MANUAL_VERIFICATION`** | 0 | **21** | **21 (`7.4%`)** |
| **Programs Extracted (Pending Review/Dedup)** | 2,621 | **4,361** | **6,982** across **199 / 285 (`69.8%`)** |
| **Institutions with Eligibility Evidence** | 19 | **202** | **221 / 285 (`77.5%`)** |
| **Institutions with Admission/Session Evidence** | 19 | **199** | **218 / 285 (`76.5%`)** |
| **Institutions with Fee Evidence** | 18 | **106** | **124 / 285 (`43.5%`)** |
| **Institutions with Scholarship Evidence** | 19 | **159** | **178 / 285 (`62.5%`)** |
| **Institutions with Campus Mentions** | 20 | **177** | **197 / 285 (`69.1%`)** |
| **Published Records in DB** | 0 | **0** | **0 / 285 (`0.0%`)** |

---

## 2. Unresolved Conflicts & Remaining Gaps
- **Conflicting Official Evidence:** `2` (`AISMS Karachi` fee year mismatch; `Al-Karam International Institute` vs `Al-Karam International University` rename).
- **Remaining Program Gap:** `86 / 285` (`30.2%`) institutions still yielded `0` static/HTML program titles (`38` `SOURCE_UNAVAILABLE` + `48` JS-rendered/PDF/portal-only).
- **Existing DB Reconciliation Still Pending Human Approval:** `20` `unresolved_campus` offerings, `182` `eligibility_rules` with `'null'::jsonb`, `59` `classification_pending` institutions, and `280` `unverified` main campuses.

## 3. All Stage 19 Artifacts
- Proposals: `research/proposals/stage19/worklist_265.json`, `batch_01_proposals.json` .. `batch_27_proposals.json`, `stage19_summary.json`.
- Reports (`research/reports/`): `STAGE_19_NATIONAL_INSTITUTION_WORKLIST.md`, `STAGE_19_OFFICIAL_SOURCE_DIRECTORY.md`, `STAGE_19_PROGRAM_RESEARCH_MATRIX.md`, `STAGE_19_CAMPUS_RECONCILIATION.md`, `STAGE_19_ELIGIBILITY_EVIDENCE_MATRIX.md`, `STAGE_19_ADMISSIONS_RESEARCH_MATRIX.md`, `STAGE_19_FEES_SCHOLARSHIPS_MATRIX.md`, `STAGE_19_BATCH_PROGRESS_REPORT.md`, `STAGE_19_DATA_QUALITY_REPORT.md`, `STAGE_19_FINAL_REPORT.md`.
