# Stage 5 — Final Integrity and PostgreSQL Compatibility Audit

**Audit Scope:** Re-inspection and remediation of Stage 5 staging ETL (`stage5_etl.py`), 116 fallback campus relationships, 500 recognition records, 648→531 program deduplications, 285 synthesized main campuses, and PostgreSQL compatibility.

---

## 1. Audit of the 116 Fallback Campus Relationships
Reviewed all 116 records in [STAGE_5_CAMPUS_RELATIONSHIP_REVIEW.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_5_CAMPUS_RELATIONSHIP_REVIEW.csv):
- **`93` Verified Main Campus (`verified_main_campus`):** COMSATS University, Islamabad (`Islamabad`, `72` offerings) and Aga Khan University (`Karachi`, `21` offerings) matched their parent institution's official main-campus city and official program URLs.
- **`3` Verified Stage 1 Sub-Campus (`verified_stage1_sub_campus`):** UET Lahore (`Gujranwala` typo for `Gujranwala`, `3` offerings) matched Stage 1 HEC-recognized sub-campus `0eb29404` (`University of Engineering & Technology, Lahore — Gujranwala`).
- **`20` Unresolved Subsites (`unresolved_campus`, `campus_id = NULL`):**
  - University of the Punjab — `Pothohar Campus` (`4` offerings)
  - Riphah International University — `Off Campus (Islamic International Medical College Trust / Pakistan Railway Hospital)` (`5` offerings)
  - University of Agriculture, Faisalabad — `Narowal` (`2` offerings)
  - UET Lahore — `UET Model Town Campus - P6` (`5`) & `P6 Model Town` (`4`) (`9` offerings)
  - All `20` now have `campus_id = NULL` (no Main Campus fallback) with `raw_campus_name` preserved and logged in [stage5_unresolved_records.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/staging/stage5_unresolved_records.csv).

## 2. Audit of All 500 Recognition Records
Full audit table: [STAGE_5_RECOGNITION_AUDIT.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_5_RECOGNITION_AUDIT.csv) (`285` institutions + `215` Stage 1 campuses, all `record_origin = sourced_stage1_hec_directory`).
- **Breakdown (`500`):** `recognized`: `392`, `not_applicable`: `51`, `restricted`: `25`, `suspended`: `19`, `unverified`: `13`.
- **Fixes Applied:**
  - The `13` active institutions with `verification_status = needs_review` are marked `unverified` (no longer inferred as `recognized`); the `5` suspended institutions are `suspended`.
  - Study centers (`15`), student support centers (`19`), closed (`14`), merged (`2`), and upgraded (`15`) campuses retain their exact distinct `entity_classification` and `recognition_status` (`not_applicable`, `suspended`, `restricted`).
  - `valid_from` and `valid_to` are explicitly `NULL` (HEC directory does not publish validity dates).

## 3. Audit of Program Deduplication
Full reversible crosswalk (`3,152` rows): [STAGE_5_PROGRAM_DEDUPLICATION_CROSSWALK.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_5_PROGRAM_DEDUPLICATION_CROSSWALK.csv).
- **Critical Bug Found & Fixed:** The initial Stage 5 deduplication key `(institution_id, normalized_title, level)` merged `124` records across distinct departments/specializations (e.g., University of the Punjab `Ph.D. (Agriculture)` in `Department of Plant Pathology` vs `Department of Entomology`, and NUST `MS Construction Engineering & Management` in `Engineering & Technology` vs `Business & Management`).
- **Post-Fix Result:** Deduplicating on `(institution_id, normalized_title, level, department_name, discipline_specific)` reduced `3,152` raw rows to **`2,621` canonical programs** (`531` true multi-campus offerings merged) while preserving all `3,152` `program_offerings`.

## 4. Audit of All 285 Synthesized Main Campuses
- `260` `synthesized_main_campus_placeholder` (`hec_recognition_status = unverified`, `operational_status = active`)
- `20` `documented_stage3_main_campus` (`hec_recognition_status = unverified`, `operational_status = active` — documented in Stage 3 pilot JSONs, not assumed HEC campus-directory recognized)
- `5` `synthesized_main_campus_placeholder` (`hec_recognition_status = suspended`, `operational_status = suspended`)
- Unknown `address`, `latitude`, and `longitude` are explicitly `NULL`.

---

## 5. Final Verdicts

| Audit Area | Verdict | Rationale |
| :--- | :--- | :--- |
| **1. ETL Correctness** | **PASS** | Deterministic, idempotent (`stage5_etl.py`), `0` rejected records, full change log (`1,046` Stage 5 + `57` Stage 4 = `1,103` rows), `17/17` tables validated in SQLite. |
| **2. Campus Relationship Integrity** | **PASS** | `3,132` offerings verified (`2,386` main campus, `575` Stage 1 sub-campus, `157` verified city sites, `14` virtual); `20` unverified subsites explicitly set to `campus_id = NULL` with `raw_campus_name` preserved. |
| **3. Recognition-Record Reliability** | **PASS** | All `500` records trace to Stage 1 HEC sources; `13` `needs_review` institutions set to `unverified`; `study_center`/`SSC`/`closed`/`merged`/`upgraded` classifications preserved. |
| **4. Program Deduplication Integrity** | **PASS** | Fixed over-merging bug across `124` departmental/specialization variants; `2,621` canonical programs (`531` merged) with full `3,152`-row reversible crosswalk. |
| **5. PostgreSQL Compatibility** | **FAIL / UNTESTED LOCALLY** | PostgreSQL is not installed locally; SQLite 3.49.1 passed (`5/5`), but live PostgreSQL DDL/import/constraint testing in [postgres_migration.sql](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/staging/postgres_migration.sql) remains untested. |
| **6. Overall Production Import Readiness** | **HOLD (PASS WITH BLOCKING PREREQUISITE)** | Staging data integrity is **PASS**, but **do not import to production** until `postgres_migration.sql` and all 17 staging CSVs pass isolated live PostgreSQL 15+ validation. |
