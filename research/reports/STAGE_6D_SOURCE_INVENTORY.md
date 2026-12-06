# Stage 6D — Real Stage 5 Source Dataset Inventory

**Source Directory:** `research/staging/data/` (UTF-8, comma-delimited, inspected strictly read-only)  
**Total Records Across 17 Tables:** `31,404`

| # | Filename | Exists | Rows | Cols | Primary Key | Unique PKs | Dup PKs | Valid UUID PKs |
| ---: | :--- | :---: | ---: | ---: | :--- | ---: | ---: | ---: |
| 1 | `sources.csv` | Yes | 1,605 | 4 | `source_id` | 1,605 | 0 | 1,605 |
| 2 | `accreditation_bodies.csv` | Yes | 16 | 6 | `record_id` | 16 | 0 | 16 |
| 3 | `institutions.csv` | Yes | 285 | 16 | `record_id` | 285 | 0 | 285 |
| 4 | `campuses.csv` | Yes | 500 | 14 | `record_id` | 500 | 0 | 500 |
| 5 | `departments.csv` | Yes | 726 | 5 | `department_id` | 726 | 0 | 726 |
| 6 | `programs.csv` | Yes | 2,621 | 16 | `program_id` | 2,621 | 0 | 2,621 |
| 7 | `program_offerings.csv` | Yes | 3,152 | 12 | `offering_id` | 3,152 | 0 | 3,152 |
| 8 | `eligibility_rules.csv` | Yes | 182 | 15 | `rule_id` | 182 | 0 | 182 |
| 9 | `admission_cycles.csv` | Yes | 61 | 12 | `cycle_id` | 61 | 0 | 61 |
| 10 | `fee_schedules.csv` | Yes | 793 | 10 | `schedule_id` | 793 | 0 | 793 |
| 11 | `fee_components.csv` | Yes | 2,562 | 6 | `component_id` | 2,562 | 0 | 2,562 |
| 12 | `scholarships.csv` | Yes | 226 | 8 | `scholarship_id` | 226 | 0 | 226 |
| 13 | `program_accreditations.csv` | Yes | 10,788 | 17 | `record_id` | 10,788 | 0 | 10,788 |
| 14 | `qualifications.csv` | Yes | 4,734 | 13 | `record_id` | 4,734 | 0 | 4,734 |
| 15 | `recognition_records.csv` | Yes | 500 | 15 | `recognition_id` | 500 | 0 | 500 |
| 16 | `fact_verifications.csv` | Yes | 285 | 7 | `verification_id` | 285 | 0 | 285 |
| 17 | `change_log.csv` | Yes | 1,368 | 9 | `change_id` | 1,368 | 0 | 1,368 |

**Format & Type Checks:** `0` timestamp parse errors (`dt_errors_count = 0`), `0` ISO date parse errors (`d_errors_count = 0`), `0` invalid `fee_components.amount` (`fc_bad_num = 0`), `0` invalid `programs` numeric fields (`prog_bad_num_count = 0`), `0` invalid `change_log.entity_id` UUIDs (`cl_bad_uuid = 0`).
