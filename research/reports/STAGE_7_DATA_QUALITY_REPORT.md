# Stage 7 — Post-Import Data-Quality & Publication-Safety Report

**Observed PostgreSQL 16.6 Query Outputs (`uniguide_test_6b`):**
- `institutions` in `publication_state = 'draft'`: **`285`** (`0` submitted/approved/published)
- `published_institutions` view count: **`0`**
- `published_programs` view count: **`0`**
- `published_accreditations` view count: **`0`**
- `scholarships` with `is_ongoing IS NULL`: **`226`** (`scholarships_is_ongoing_not_null = 0`)
- `program_offerings` with `campus_id IS NULL`: **`20`** (`unresolved_campus` preserved)
- `program_accreditations` with `matched_institution_id IS NULL`: **`4,576`**
- `qualifications` with `matched_institution_id IS NULL`: **`11`**
- `fee_schedules` with `is_session_dated = TRUE`: **`793`**
- `program_accreditations` `validity_precision` distribution: `undated`: **`6,771`**, `year_end`: **`2,231`**, `batch_bound`: **`1,786`**
- Post-smoke-test `institutions WHERE publication_state != 'draft'`: **`0`**

All Stage 7 data-quality and publication-safety invariants are confirmed.
