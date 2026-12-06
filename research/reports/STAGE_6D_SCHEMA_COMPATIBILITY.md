# Stage 6D — Source-to-Target Schema Compatibility Audit

**Target Pipeline:** [stage6c_importer.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/etl/stage6c_importer.py) + SQLAlchemy 2.0 models (`backend/app/models/`)

## 1. Compatibility & Transformation Summary
- **Unique & Natural Key Constraints:**
  - `uq_programs_canonical` (`programs.csv`): `0` conflicts across `2,621` rows.
  - `uq_sources_auth_url` (`sources.csv`): `0` duplicates across `1,605` rows.
- **Importer Transformations Verified:**
  1. `fee_schedules.academic_session` → `session_start_year`, `session_end_year`, `is_session_dated`: `793/793` parsed cleanly (`0` unparsed sessions).
  2. `program_accreditations` (`batch_from`/`to`, `session_start`/`end`) → `valid_from_date`, `valid_to_date`, `validity_precision`: `2,231` `year_end`, `1,786` `batch_bound` (`valid_to_date = NULL`), `6,771` `undated` (`valid_to_date = NULL`).
  3. `qualifications` → `qualification_scope = 'hec_level_7_8_noc'` (preserves Level 7–8 NOC scope without claiming full PQR).
  4. `scholarships` → `is_ongoing = True`, `application_deadline_date = NULL` (no deadline fabricated).
  5. `publication_state` → defaults to `'draft'` (`default_pub_state='draft'`) so imported records require explicit reviewer approval before public visibility.

## 2. Compatibility Risks & Findings
- **MEDIUM — `valid_to_date` Precision on `batch_bound` (`1,786` rows):** Records with `batch_from` only (`batch_to` empty) map to `valid_to_date = NULL` and `validity_precision = 'batch_bound'`, so `published_accreditations` safely classifies them as `accredited_undated_caution` rather than assuming current validity.
- **LOW — Unmapped Empty Columns in `campuses.csv`:** `address`, `latitude`, `longitude` in `campuses.csv` are 100% empty (`""`) and default to `NULL` in `Campus`.
- **LOW — `eligibility_rules.csv` Lacks `structured_criteria`:** Currently all `182` rows have `official_wording` only (`structured_criteria = NULL` until NLP/manual structuring).
