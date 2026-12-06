# Stage 5 — Controlled Staging ETL & Database Validation Report

**ETL Script:** [stage5_etl.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/scripts/stage5_etl.py)  
**DB Validation Script:** [stage5_db_validate.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/scripts/stage5_db_validate.py)  
**ETL Statistics:** [stage5_etl_stats.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/staging/stage5_etl_stats.json)  
**DB Validation Results:** [stage5_validation_results.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/stage5_validation_results.json)  
**ETL Change Log:** [STAGE_5_ETL_CHANGE_LOG.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/staging/STAGE_5_ETL_CHANGE_LOG.csv) (`1,143` Stage 5 changes; `1,200` combined with Stage 4)

## 1. Original vs. Staging Record Counts

| Entity / Table | Original Normalized Count | Staging Count | Delta / Explanation |
| :--- | ---: | ---: | :--- |
| `institutions` | 285 | 285 | 11 HEC `detail_source_url` spaces percent-encoded |
| `campuses` | 215 (sub-campuses only) | 500 | +285 synthesized canonical `main_campus` rows + 215 Stage 1 sub-campuses/centers |
| `departments` | 0 (inline text) | 726 | Extracted distinct `(institution_id, department_name)` pairs |
| `programs` | 3,152 | 2,504 | 648 multi-campus/title duplicates merged into canonical programs |
| `program_offerings` | 3,152 | 3,152 | All 3,152 offerings preserved (`campus_id` resolved on 100%) |
| `eligibility_rules` | 182 | 182 | `institution_id` backfilled on all 134 institution/level-wide rules (`48` offering-specific) |
| `admission_cycles` | 61 | 61 | Blank `cycle_name` populated from `intake_name` |
| `fee_schedules` | 793 | 793 | Preserved with original `academic_session` and `currency` |
| `fee_components` | 0 (flat columns) | 2,562 | Unpivoted non-null fee amounts from `fee_schedules` |
| `scholarships` | 226 | 226 | Unchanged |
| `accreditation_bodies` | 16 | 16 | Unchanged |
| `program_accreditations` | 10,788 | 10,788 | Unchanged (all safety flags retained) |
| `qualifications` | 4,734 | 4,734 | HEC Level 7–8 NOCs preserved |
| `recognition_records` | 0 | 500 | Derived from Stage 1 `institutions` (285) + `campuses` (215) |
| `sources` | 0 | 1,599 | Deduplicated official URL provenance |
| `fact_verifications` | 0 | 285 | Institution-level verification baseline |
| `change_log` | 57 (Stage 4) | 1,200 | 57 Stage 4 + 1,143 Stage 5 ETL changes |

## 2. Critical Stage 4 Findings Resolved

1. **Malformed URLs (`4` field occurrences):**  
   `http://School of Social Sciences &amp; Humanities` on NUST `MS/PhD Construction Engineering & Management` (`372a853c`, `482882b0`) was set to `NULL` (empty in CSV) in both `programs` and `program_offerings` rather than fabricated, and logged in `STAGE_5_ETL_CHANGE_LOG.csv` + `stage5_unresolved_records.csv`. Additionally, 11 HEC `detail_source_url` values with unencoded spaces were percent-encoded.
2. **Main Campuses & Offering Campus Resolution (`3,152 / 3,152` resolved):**
   - `2,264` offerings resolved to synthesized `main_campus` rows.
   - `601` offerings resolved directly to Stage 1 `campuses.csv` sub-campus UUIDs.
   - `157` offerings resolved to `main_campus_city_site` (Riphah Islamabad/Rawalpindi sites).
   - `14` offerings resolved to `virtual_via_main_campus` with `mode = 'online'`.
   - `116` offerings had Stage 3 sub-site strings without a dedicated Stage 1 sub-campus row; mapped to main-campus fallback and explicitly flagged in `stage5_unresolved_records.csv`.
3. **Eligibility Relationships (`182` rules):**
   - `48` `offering_specific` rules + `134` `institution_or_level_wide` rules now carry a verified `institution_id` FK.
   - **P20 MUET (`e9120e91`)** remains explicitly unverified (`0` rules, logged in `stage5_unresolved_records.csv`).

## 3. Isolated Database Validation Results

- **Environment:** PostgreSQL (`psql`) is not installed in the local Windows environment; isolated relational validation was executed against **SQLite 3.49.1** ([stage5_test.db](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/staging/stage5_test.db)) using [schema.sql](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/staging/schema.sql) with `PRAGMA foreign_keys = ON`.
- **All 5 DB Test Suites Passed:**
  - `17/17` staging tables loaded with exact CSV row counts.
  - `0` foreign key violations (`PRAGMA foreign_key_check`).
  - Transaction rollback verified (`285 -> 286 -> ROLLBACK -> 285`).
  - Idempotent repeat import verified (all 17 table counts unchanged).
  - Publication-safety SQL gates verified (`267` active official institutions, `18` blocked/`needs_review` institutions, `0` study_center/SSC marked recognized, `3,152/3,152` offerings with valid `campus_id`, `0` PNMC fake marked official, `54` NAEAC not accredited, `90` expired/stopped/withdrawn accreditations).
