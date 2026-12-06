# Stage 6D — Read-Only Import Simulation

**Simulation Method:** Pure in-memory read-only compatibility simulation against empty target schema (`0` DB writes executed; `uniguide_stage5b_test` and `uniguide_test_6b` untouched).

| Table | Source Rows | Mappable Rows | Expected Inserts (Clean DB) | Expected Updates | Unchanged | Rejected | Unresolved Relationships |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sources` | 1,605 | 1,605 | 1,605 | 0 | 0 | 0 | 0 |
| `accreditation_bodies` | 16 | 16 | 16 | 0 | 0 | 0 | 0 |
| `institutions` | 285 | 285 | 285 | 0 | 0 | 0 | 0 |
| `campuses` | 500 | 500 | 500 | 0 | 0 | 0 | 0 |
| `departments` | 726 | 726 | 726 | 0 | 0 | 0 | 0 |
| `programs` | 2,621 | 2,621 | 2,621 | 0 | 0 | 0 | 0 |
| `program_offerings` | 3,152 | 3,152 | 3,152 | 0 | 0 | 0 | 20 (`campus_id=NULL`) |
| `eligibility_rules` | 182 | 182 | 182 | 0 | 0 | 0 | 0 |
| `admission_cycles` | 61 | 61 | 61 | 0 | 0 | 0 | 0 |
| `fee_schedules` | 793 | 793 | 793 | 0 | 0 | 0 | 0 |
| `fee_components` | 2,562 | 2,562 | 2,562 | 0 | 0 | 0 | 0 |
| `scholarships` | 226 | 226 | 226 | 0 | 0 | 0 | 0 |
| `program_accreditations` | 10,788 | 10,788 | 10,788 | 0 | 0 | 0 | 4,576 (`matched_institution_id=NULL`) |
| `qualifications` | 4,734 | 4,734 | 4,734 | 0 | 0 | 0 | 11 (`matched_institution_id=NULL`) |
| `recognition_records` | 500 | 500 | 500 | 0 | 0 | 0 | 0 |
| `fact_verifications` | 285 | 285 | 285 | 0 | 0 | 0 | 0 |
| `change_log` | 1,368 | 1,368 | 1,368 | 0 | 0 | 0 | 0 |
| **TOTAL** | **31,404** | **31,404** | **31,404** | **0** | **0** | **0** | **4,607** (valid nullable FKs) |
