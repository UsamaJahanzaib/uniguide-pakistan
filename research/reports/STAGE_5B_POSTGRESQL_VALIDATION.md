# Stage 5B — PostgreSQL 16.6 Production-Compatibility Validation Report

**PostgreSQL Engine Tested:** `PostgreSQL 16.6, compiled by Visual C++ build 1942, 64-bit` (official EnterpriseDB Windows x64 distribution, isolated portable instance on `127.0.0.1:55432`, database `uniguide_stage5b_test`)  
**Migration Script:** [postgres_migration.sql](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/staging/postgres_migration.sql)  
**Validation Script:** [stage5b_postgres_validate.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/scripts/stage5b_postgres_validate.py)  
**Machine-Readable Results:** [STAGE_5B_VALIDATION_RESULTS.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_5B_VALIDATION_RESULTS.json)  
**Main-Campus Operational Status Audit:** [STAGE_5B_OPERATIONAL_STATUS_REVIEW.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_5B_OPERATIONAL_STATUS_REVIEW.csv)

---

## 1. Main-Campus Operational Status Review (`285` Synthesized Records)
- **`265` Non-Pilot Placeholders (`260` previously `active` + `5` previously `suspended`) → `operational_status = unknown`:**  
  No direct campus-level operational evidence exists in Stage 1 `campuses.csv` for non-pilot main campuses. All `265` were updated to `operational_status = unknown` (rather than inferred from parent `institutions.operational_status`), with every correction logged in [STAGE_5_ETL_CHANGE_LOG.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/staging/STAGE_5_ETL_CHANGE_LOG.csv) (`1,311` Stage 5 changes; `1,368` total in `change_log.csv`).
- **`20` Documented Stage 3 Main Campuses → `operational_status = active`:**  
  Retained as `active` based on direct Stage 3 retrieval from official university websites and prospectuses, while keeping `hec_recognition_status = unverified` at the campus-table level.

## 2. PostgreSQL Environment & Migration Execution
- **Environment Status:** Provisioned an isolated local **PostgreSQL 16.6** cluster (`initdb` + `pg_ctl` on port `55432`, `UTF8`, `trust` auth on localhost only) with `psycopg 3.3.9` — zero changes to any system-wide service or production database.
- **Migration Status:** [postgres_migration.sql](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/staging/postgres_migration.sql) executed cleanly in one transaction (`UUID` PKs/FKs, `BOOLEAN`, `NUMERIC`, `DATE`, `TIMESTAMPTZ`, `CHECK` constraints, `UNIQUE` constraints, and `uq_programs_canonical` expression index).

## 3. All 17 Table Import Results (`COPY ... WITH (FORMAT csv, HEADER true, NULL '')`)

| Table | Staging CSV Rows | PostgreSQL Imported Rows | Status |
| :--- | ---: | ---: | :--- |
| `sources` | 1,605 | 1,605 | Exact Match |
| `accreditation_bodies` | 16 | 16 | Exact Match |
| `institutions` | 285 | 285 | Exact Match |
| `campuses` | 500 | 500 | Exact Match |
| `departments` | 726 | 726 | Exact Match |
| `programs` | 2,621 | 2,621 | Exact Match |
| `program_offerings` | 3,152 | 3,152 | Exact Match |
| `eligibility_rules` | 182 | 182 | Exact Match |
| `admission_cycles` | 61 | 61 | Exact Match |
| `fee_schedules` | 793 | 793 | Exact Match |
| `fee_components` | 2,562 | 2,562 | Exact Match |
| `scholarships` | 226 | 226 | Exact Match |
| `program_accreditations` | 10,788 | 10,788 | Exact Match |
| `qualifications` | 4,734 | 4,734 | Exact Match |
| `recognition_records` | 500 | 500 | Exact Match |
| `fact_verifications` | 285 | 285 | Exact Match |
| `change_log` | 1,368 | 1,368 | Exact Match |

## 4. Constraint, Rollback, Idempotency & Query Validation (`8/8 PASS`)
- **Duplicate Prevention:** `UniqueViolation` raised and rolled back on duplicate `accreditation_bodies` PK/code insert.
- **Foreign-Key Rejection:** `ForeignKeyViolation` raised and rolled back on invalid `departments.institution_id`.
- **Transaction Rollback:** `285 → 286 → ROLLBACK → 285` verified.
- **Repeat Import Idempotency:** All `17` tables loaded into `TEMP TABLE (LIKE ...) ON COMMIT DROP` followed by `INSERT ... ON CONFLICT DO NOTHING`; all `17` counts remained identical.
- **Update & Correction Workflow:** Transactional `UPDATE institutions` + `INSERT INTO change_log` verified and reverted cleanly.
- **Student-Facing & Publication-Safety SQL Queries:**
  - `recognized_active_universities`: `267` (and `18` `suspended`/`needs_review` excluded)
  - `universities_with_recognized_subcampuses`: `59`
  - `programs_offered_at_comsats_lahore`: `51`
  - `eligibility_rules_total_with_institution`: `182`
  - `admission_cycles`: `24` `open`, `24` `closed` (out of `61`)
  - `fee_schedules_pkr`: `791` (out of `793`), `scholarships_total`: `226`
  - `professionally_accredited_programs`: `6,414` (`38` PNMC fake, `54` NAEAC not accredited, `90` expired/stopped/withdrawn excluded)
  - `main_campuses_operational_unknown`: `265`, `main_campuses_operational_active_documented`: `20`, `offerings_unresolved_null_campus`: `20`

## 5. Reproducible Setup & Import Procedure
1. Ensure PostgreSQL 15+ and `psycopg[binary]` are available.
2. Create an isolated target database (e.g., `CREATE DATABASE uniguide_staging;`).
3. Apply [postgres_migration.sql](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/staging/postgres_migration.sql).
4. Run [stage5_etl.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/scripts/stage5_etl.py) to regenerate deterministic staging CSVs in `research/staging/data/`.
5. Run [stage5b_postgres_validate.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/scripts/stage5b_postgres_validate.py) to import all `17` CSVs in dependency order and verify all `8` validation gates.

## 6. Remaining Blockers (Data Coverage, Not PostgreSQL)
- **Zero PostgreSQL technical blockers remain.**
- **Preserved Data-Coverage Limitations (Require Publication Rules in App/API):**
  - `20` unverified subsite offerings have `campus_id = NULL` (`unresolved_campus`).
  - `18` institutions (`5` `suspended`, `13` `needs_review`), `59` `classification_pending` institutions, P20 MUET `0` eligibility rules (Cloudflare 403), NCH `0` records (Cloudflare 403), and HEC full PQR login gate.
