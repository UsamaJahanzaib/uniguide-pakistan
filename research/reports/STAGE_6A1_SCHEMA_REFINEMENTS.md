# Stage 6A.1 — Schema Refinements (Tasks 1 & 2)

**Status:** Versioned Refinement (`STAGE_6A1`, superseding Stage 6A SQL gaps without altering Stage 1–6A artifacts or staging data).

---

## 1. Accreditation Date-Based Validity Semantics (Task 1)

### Schema Additions on `program_accreditations`
```sql
ALTER TABLE program_accreditations
    ADD COLUMN valid_from_date DATE,
    ADD COLUMN valid_to_date DATE,
    ADD COLUMN validity_precision TEXT NOT NULL DEFAULT 'undated'
        CHECK (validity_precision IN ('exact_date', 'year_end', 'batch_bound', 'undated'));
```
- **Rationale:** Replaces fragile substring regex matching (`~ '(19\d{2}|20[01]\d|202[0-5])'`) which could misclassify `"2024-2027"` as expired.
- **Rules:**
  - `valid_to_date >= CURRENT_DATE` → `currently_accredited`
  - `valid_to_date < CURRENT_DATE` → `accredited_historical_bound_warning` (or `blocked_expired` if `status_normalized = 'expired'` / `verification_status = 'expired'`)
  - `valid_to_date IS NULL` AND `valid_from_date IS NULL` → `accredited_undated_caution` (never treated as permanent)
  - `conditional_or_provisional`, `zero_or_interim_phase`, `reaccreditation`, `under_process`, `noc_issued` → `conditional_or_in_process`
  - `not_accredited`, `fake_unrecognized`, `expired`, `suspended_or_stopped`, `noc_declined_or_withdrawn` → **hard-excluded** from `published_accreditations`.

### SQL Test Cases (6 Required Scenarios, Reference Date `2026-12-02`)

```sql
-- Test 1: 2024-2025 (valid_from_date='2024-01-01', valid_to_date='2025-12-31', status='accredited')
-- Expected: publication_accreditation_tier = 'accredited_historical_bound_warning' (NOT currently_accredited)

-- Test 2: 2024-2027 (valid_from_date='2024-01-01', valid_to_date='2027-12-31', status='accredited')
-- Expected: publication_accreditation_tier = 'currently_accredited' (fixes Stage 6A regex bug)

-- Test 3: Expired accreditation (status_normalized='expired' OR verification_status='expired')
-- Expected: 0 rows returned in published_accreditations (hard-excluded)

-- Test 4: Missing expiry date (valid_from_date=NULL, valid_to_date=NULL, status='accredited')
-- Expected: publication_accreditation_tier = 'accredited_undated_caution' (never permanent)

-- Test 5: Conditional accreditation (status_normalized='conditional_or_provisional')
-- Expected: publication_accreditation_tier = 'conditional_or_in_process'

-- Test 6: Withdrawn accreditation (status_normalized='noc_declined_or_withdrawn')
-- Expected: 0 rows returned in published_accreditations (hard-excluded)
```

---

## 2. Current vs. Historical Separation for Admissions & Fees (Task 2)

### Schema Additions on `fee_schedules`
```sql
ALTER TABLE fee_schedules
    ADD COLUMN session_start_year SMALLINT,
    ADD COLUMN session_end_year SMALLINT,
    ADD COLUMN is_session_dated BOOLEAN NOT NULL DEFAULT FALSE;
```
- **Current Fee Rule:** `is_session_dated = TRUE AND session_end_year >= EXTRACT(YEAR FROM CURRENT_DATE)::SMALLINT` (`published_current_fee_schedules`).
- **Historical / Undated Fee Rule:** `is_session_dated = FALSE OR session_end_year < EXTRACT(YEAR FROM CURRENT_DATE)::SMALLINT` (`published_historical_fee_schedules`, with explicit `fee_freshness_label`: `'historical'` vs `'undated_uncertain'`).
- **Current Admission Rule:** `admission_status = 'open' AND application_deadline_date >= CURRENT_DATE AND (application_open_date IS NULL OR application_open_date <= CURRENT_DATE)` (`published_current_admissions`). Stale `open` claims (`deadline < CURRENT_DATE`) and undated `open` rows (`deadline IS NULL`) are **excluded** from `published_current_admissions` and routed to `published_historical_admissions`.
