# Stage 7.1 — Audit 2: Independent Database Reconciliation

**Target Database:** `uniguide_test_6b` (`alembic_version = 0003_stage6d2_scholarships`)  
**Method:** Direct PostgreSQL `SELECT` queries compared against `research/staging/data/*.csv`.

| Table | CSV Rows | DB Rows | Unique DB PKs | Missing Source PKs | Unexpected DB PKs | Dup PKs | `publication_state` Distribution | Status |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- | :---: |
| `sources` | 1,605 | 1,605 | 1,605 | 0 | 0 | 0 | N/A | **PASS** |
| `accreditation_bodies` | 16 | 16 | 16 | 0 | 0 | 0 | N/A | **PASS** |
| `institutions` | 285 | 285 | 285 | 0 | 0 | 0 | `draft`: 285 | **PASS** |
| `campuses` | 500 | 500 | 500 | 0 | 0 | 0 | `draft`: 500 | **PASS** |
| `departments` | 726 | 726 | 726 | 0 | 0 | 0 | N/A | **PASS** |
| `programs` | 2,621 | 2,621 | 2,621 | 0 | 0 | 0 | `draft`: 2,621 | **PASS** |
| `program_offerings` | 3,152 | 3,152 | 3,152 | 0 | 0 | 0 | `draft`: 3,152 | **PASS** |
| `eligibility_rules` | 182 | 182 | 182 | 0 | 0 | 0 | `draft`: 182 | **PASS** |
| `admission_cycles` | 61 | 61 | 61 | 0 | 0 | 0 | `draft`: 61 | **PASS** |
| `fee_schedules` | 793 | 793 | 793 | 0 | 0 | 0 | `draft`: 793 | **PASS** |
| `fee_components` | 2,562 | 2,562 | 2,562 | 0 | 0 | 0 | N/A | **PASS** |
| `scholarships` | 226 | 226 | 226 | 0 | 0 | 0 | `draft`: 226 | **PASS** |
| `program_accreditations` | 10,788 | 10,788 | 10,788 | 0 | 0 | 0 | `draft`: 10,788 | **PASS** |
| `qualifications` | 4,734 | 4,734 | 4,734 | 0 | 0 | 0 | `draft`: 4,734 | **PASS** |
| `recognition_records` | 500 | 500 | 500 | 0 | 0 | 0 | N/A | **PASS** |
| `fact_verifications` | 285 | 285 | 285 | 0 | 0 | 0 | N/A | **PASS** |
| `change_log` | 1,368 | 1,368 | 1,368 | 0 | 0 | 0 | N/A | **PASS** |
| **TOTAL** | **30,404** | **30,404** | **30,404** | **0** | **0** | **0** | **100% `draft` on all publishable tables** | **PASS** |
