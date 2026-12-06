# Stage 5C — Import & Reconciliation Integrity Report

**Database Tested:** `uniguide_stage5b_test` (PostgreSQL 16.6) vs `research/staging/data/*.csv`

## 1. 17-Table CSV-to-PostgreSQL Reconciliation (`17 / 17 Exact Match`)

| Table | CSV Rows | PostgreSQL Rows | Match |
| :--- | ---: | ---: | :--- |
| `sources` | 1,605 | 1,605 | Yes |
| `accreditation_bodies` | 16 | 16 | Yes |
| `institutions` | 285 | 285 | Yes |
| `campuses` | 500 | 500 | Yes |
| `departments` | 726 | 726 | Yes |
| `programs` | 2,621 | 2,621 | Yes |
| `program_offerings` | 3,152 | 3,152 | Yes |
| `eligibility_rules` | 182 | 182 | Yes |
| `admission_cycles` | 61 | 61 | Yes |
| `fee_schedules` | 793 | 793 | Yes |
| `fee_components` | 2,562 | 2,562 | Yes |
| `scholarships` | 226 | 226 | Yes |
| `program_accreditations` | 10,788 | 10,788 | Yes |
| `qualifications` | 4,734 | 4,734 | Yes |
| `recognition_records` | 500 | 500 | Yes |
| `fact_verifications` | 285 | 285 | Yes |
| `change_log` | 1,368 | 1,368 | Yes |

## 2. Critical Finding: `ON CONFLICT DO NOTHING` Update-Loss Risk
- **Observed Behavior (`task5_on_conflict_do_nothing_silently_discards_source_updates = true`):**  
  When we simulated an upstream change to `accreditation_bodies.name` (`PEC`) and ran `INSERT ... ON CONFLICT (record_id) DO NOTHING`, PostgreSQL **silently ignored the updated name** and kept the stale value without raising an error or logging a change.
- **Implication:** `ON CONFLICT DO NOTHING` is safe **only** for re-importing an unchanged snapshot (idempotency). For incremental/refreshed source imports, the ETL loader **must** use `ON CONFLICT (pk) DO UPDATE SET ... WHERE (...) IS DISTINCT FROM (...)` paired with `change_log` audit insertion (or append-only versioned records for time-bounded facts).
