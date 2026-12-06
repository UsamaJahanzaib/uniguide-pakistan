# Stage 5C — Data Update & Historical Preservation Test

**Execution Method:** Executed inside a single rolled-back PostgreSQL 16.6 transaction (`stage5c_pg_suite.py`) against `uniguide_stage5b_test`. Zero real staging records were altered (`change_log` remained at `1,368` rows post-rollback).

## 5 Lifecycle Mutation Simulations

| Simulation | Mechanism Tested | Previous Value Preserved? | Source Provenance & Timestamp | Change Logged? | Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1. Fee amount changing between sessions | Appended new `fee_schedules` row (`2027-2028`) without overwriting prior session (`793 → 794`) + `change_log` entry | Yes (`old_preserved = true`) | `source_url` + `retrieved_at = NOW()` | Yes | **PASS** |
| 2. Admission deadline extended | `UPDATE admission_cycles` (`2026-12-15 → 2026-12-31`) + `change_log` (`old_value = 2026-12-15`) | Yes (in `change_log`) | `changed_by`, `changed_at = NOW()`, `reason` | Yes | **PASS** |
| 3. Program accreditation expiring | `UPDATE program_accreditations` (`accredited → expired`, `verification_status = expired`) + `change_log` | Yes (in `change_log`) | `changed_by`, `changed_at = NOW()`, `reason` | Yes | **PASS** |
| 4. Campus recognition status changing | `UPDATE campuses` (`recognized → restricted`) + `change_log` | Yes (in `change_log`) | `changed_by`, `changed_at = NOW()`, `reason` | Yes | **PASS** |
| 5. University official name changing | `UPDATE institutions` (`Abasyn University → Renamed Test University`) + `change_log` | Yes (in `change_log`) | `changed_by`, `changed_at = NOW()`, `reason` | Yes | **PASS** |

**Architectural Recommendation:** For `fee_schedules`, `admission_cycles`, and `program_accreditations`, append new session/batch rows rather than updating in place; for master entities (`institutions`, `campuses`), require transactional `change_log` writes alongside any `UPDATE` (enforced via application service layer or PostgreSQL `AFTER UPDATE` trigger).
