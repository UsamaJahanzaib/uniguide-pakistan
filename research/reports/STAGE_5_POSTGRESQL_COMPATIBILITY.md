# Stage 5 — PostgreSQL Compatibility Report

**Local Environment Check:** PostgreSQL (`psql`, `postgres` service, `C:\Program Files\PostgreSQL`, `docker`, `psycopg2`, `psycopg`) is **not installed** in the local Windows environment.  
**Important:** SQLite 3.49.1 validation ([stage5_validation_results.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/stage5_validation_results.json)) **does not** constitute PostgreSQL validation.

## 1. PostgreSQL-Specific DDL Prepared
Target PostgreSQL 15+ migration script: [postgres_migration.sql](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/staging/postgres_migration.sql)

### Key Type & Constraint Differences (SQLite vs. PostgreSQL)
1. **`UUID` vs. `TEXT`:** All primary and foreign keys (`record_id`, `program_id`, `offering_id`, `campus_id`, etc.) are valid RFC-4122 UUIDs (UUIDv4/UUIDv5) in staging CSVs and map directly to native `UUID` in `postgres_migration.sql`.
2. **`BOOLEAN` (`is_main_campus`, `is_refundable`):** Staging CSVs currently store `0`/`1` integers for SQLite compatibility; PostgreSQL `\copy` accepts `'0'`/`'1'` directly into `BOOLEAN` columns.
3. **`TIMESTAMPTZ` & `DATE`:** `retrieved_at` ISO-8601 timestamps and `admission_cycles` ISO dates (`YYYY-MM-DD`) require `NULL ''` handling in `\copy` (`WITH (FORMAT csv, HEADER true, NULL '')`).
4. **Expression-Based Unique Index on `programs`:** Because `department_key` and `discipline_specific` can be `NULL` in PostgreSQL, standard `UNIQUE(...)` allows duplicate NULL combinations unless `NULLS NOT DISTINCT` (PG 15+) or `COALESCE` is used. `postgres_migration.sql` uses `CREATE UNIQUE INDEX uq_programs_canonical ON programs (institution_id, normalized_title, level, COALESCE(department_key, ''), COALESCE(discipline_specific, ''))`.

## 2. What Remains Untested on Live PostgreSQL
- Live `\copy` ingestion of all 17 staging CSVs (`NULL ''` casting to `UUID`, `DATE`, `TIMESTAMPTZ`, `NUMERIC`, `BOOLEAN`).
- PostgreSQL `CHECK` and `UNIQUE` index enforcement under concurrent transactions.
- Rollback and idempotent `ON CONFLICT DO NOTHING` execution on PostgreSQL 15+.
- Query execution plans for publication-safety views on PostgreSQL.

## 3. Verdict on PostgreSQL Compatibility
**CONDITIONAL / UNTESTED ON LIVE POSTGRESQL** — DDL and CSV types are designed for PostgreSQL compatibility, but live PostgreSQL execution in an isolated PostgreSQL database is **mandatory** before any production import.
