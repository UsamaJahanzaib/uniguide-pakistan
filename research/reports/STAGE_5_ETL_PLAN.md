# Stage 5 — Controlled Staging ETL Plan

## 1. Purpose & Boundaries
Stage 5 transforms the Stage 1–3 normalized CSVs (`research/normalized/`) and Stage 3 raw evidence (`research/raw/stage3/*.json`) into **database-ready staging datasets** under `research/staging/data/`.
- **Preservation Guarantee:** `research/raw/` and `research/normalized/` remain **100% read-only**.
- **Auditability:** Every field transformation, URL fix/nullification, campus synthesis/mapping, program deduplication, and eligibility institution backfill is logged in `research/staging/STAGE_5_ETL_CHANGE_LOG.csv`.
- **Non-Goals:** No production database import and no frontend/website development.

## 2. Pipeline Architecture (`scripts/stage5_etl.py`)
1. **Extract (Read-Only):**
   - Read all 12 CSVs in `research/normalized/` and all 20 pilot JSONs in `research/raw/stage3/`.
   - Read `research/conflicts/STAGE_4_CHANGE_LOG.csv` and `research/conflicts/HEC_DUPLICATES_AND_CONFLICTS.csv` / `STAGE_2_CONFLICTS.csv` for provenance seeding.
2. **Validate & Quarantine:**
   - Validate PKs, FKs, URLs, numeric bounds, ISO dates, and enums.
   - Quarantine any invalid/unrepairable values into `research/staging/stage5_rejected_records.csv` and `research/staging/stage5_unresolved_records.csv` rather than silently deleting rows.
3. **Transform:**
   - **URL Remediation:**
     - Set the 4 malformed scraped-HTML URL fields (`http://School of Social Sciences &amp; Humanities` on NUST `372a853c` & `482882b0` in `programs` and `program_offerings`) to `NULL` (empty in staging CSV) and record them in `stage5_unresolved_records.csv` + `STAGE_5_ETL_CHANGE_LOG.csv` (do not fabricate URLs).
     - Percent-encode spaces in the 11 HEC SharePoint `detail_source_url` values in `institutions.csv` and log each change.
   - **Main Campus Synthesis & Campus Resolution:**
     - Synthesize 1 canonical `main_campus` row per institution in `institutions.csv` (`285` rows) with deterministic `uuid5` IDs so main-campus offerings have a valid `campus_id` FK.
     - Retain all `215` Stage 1 `campuses.csv` rows (`sub_campus`, `study_center`, `constituent`, `other`), preserving their remediated `hec_recognition_status` (`recognized`, `restricted`, `suspended`, `not_applicable`).
     - Resolve `program_offerings.campus_id` from each Stage 3 JSON's `campus_name` using an explicit, evidence-backed crosswalk (main-campus aliases → synthesized main campus; sub-campus aliases → Stage 1 `campuses.csv` `record_id`; virtual/online delivery → `mode='online'` + main campus; unverified sub-sites → mapped to parent main campus with `campus_resolution_note` logged).
   - **Program Deduplication (`programs` 1 : N `program_offerings`):**
     - Deduplicate `programs.csv` by `(institution_id, normalized_title_key)` (merging the `558` multi-campus duplicates into canonical `programs` while preserving a mapping `legacy_program_id -> canonical_program_id` in `STAGE_5_ETL_CHANGE_LOG.csv`).
     - Retain all `3,152` `program_offerings` rows linked to their canonical `program_id` and resolved `campus_id`.
   - **Department Extraction:**
     - Extract distinct `(institution_id, department_name)` pairs from `programs.csv` into `departments.csv` with deterministic `department_id` UUIDs and link `programs.department_id`.
   - **Eligibility Institution Backfill:**
     - Add `institution_id` to staging `eligibility_rules.csv`, backfilled from `offering_id -> program_offerings.institution_id` (`48` rows) and Stage 3 JSON origin (`134` institution/level-wide rules). Keep P20 MUET explicitly unverified (`0` rules).
   - **Fee Components & Provenance:**
     - Normalize flat fee columns in `fee_schedules.csv` into `fee_components.csv`.
     - Populate `sources.csv`, `recognition_records.csv`, `fact_verifications.csv`, and combined `change_log.csv`.
4. **Load (Staging + Isolated Test DB):**
   - Write idempotent staging CSVs to `research/staging/data/`.
   - Load into isolated test database (`research/staging/stage5_test.db`), verify PK/FK/UNIQUE constraints, transaction rollback, idempotent re-run, and publication-safety queries.
