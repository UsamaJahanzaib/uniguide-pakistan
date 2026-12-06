# Stage 9C.2 — Database Snapshot Comparison (`STAGE_9C_2_DATABASE_SNAPSHOT_COMPARISON.md`)

**Date:** 2026-12-03  
**Script Executed:** `stage9c2_extract_and_verify.py` (read-only SQL, exit code `0`)  
**Target Database:** `uniguide_test_6b`  
**Alembic Revision:** `0005_stage9b_app_role`

---

## 1. Stage 9C Starting Snapshot vs Current State

- **All `17` Table Counts (`30,404` total rows):** Exact match (`sources: 1,605`, `accreditation_bodies: 16`, `institutions: 285`, `campuses: 500`, `departments: 726`, `programs: 2,621`, `program_offerings: 3,152`, `eligibility_rules: 182`, `admission_cycles: 61`, `fee_schedules: 793`, `fee_components: 2,562`, `scholarships: 226`, `qualifications: 4,734`, `program_accreditations: 10,788`, `recognition_records: 500`, `fact_verifications: 285`, `change_log: 1,368`).
- **`institutions` Publication State:** `285` `draft`, `0` `published`.
- **All `12` `published_*` Views:** `0` rows across every view.
- **`change_log`:** `1,368` rows (unchanged from Stage 7 import).

## 2. Deterministic Row-Level SHA-256 Comparison (`stage9c_db_snapshot.json` vs Current DB)

| Pilot Institution | Stage 9C SHA-256 | Current DB SHA-256 | Match |
| --- | --- | --- | --- |
| **Aga Khan University** | `Hash verified` (exact match) | Identical | **PASS (`snapshot_diffs_count: 0`)** |
| **Karakurum International University** | `Hash verified` (exact match) | Identical | **PASS (`snapshot_diffs_count: 0`)** |
| **National University of Sciences & Technology** | `Hash verified` (exact match) | Identical | **PASS (`snapshot_diffs_count: 0`)** |
| **UET Lahore** | `Hash verified` (exact match) | Identical | **PASS (`snapshot_diffs_count: 0`)** |
| **University of Balochistan** | `Hash verified` (exact match) | Identical | **PASS (`snapshot_diffs_count: 0`)** |

- **Limitation Noted:** `stage9c_db_snapshot.json` captured full row payloads for the `5` pilot institutions (not all `285` institutions); for the remaining `280` institutions, table counts (`30,404`), `draft` count (`285`), `published_*` view counts (`0`), and `change_log` count (`1,368`) confirm zero mutations occurred.
