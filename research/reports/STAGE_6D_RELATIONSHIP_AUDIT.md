# Stage 6D — Cross-Table Relationship & Integrity Audit

**Execution Mode:** Pure read-only Python check across all `31,404` rows in `research/staging/data/`.

## Foreign-Key & Parent-Child Integrity Results (`0` Broken FKs)

| Relationship Edge | Bad / Orphaned FKs | Preserved Nullable / Unresolved |
| :--- | ---: | ---: |
| `campuses.parent_institution_id → institutions` | **0** | 0 |
| `departments.institution_id → institutions` | **0** | 0 |
| `programs.institution_id → institutions` | **0** | 0 |
| `programs.department_id → departments` | **0** | — |
| `program_offerings.program_id → programs` | **0** | 0 |
| `program_offerings.campus_id → campuses` | **0** | **20** (`unresolved_campus`, `campus_id = NULL`) |
| `eligibility_rules.institution_id → institutions` | **0** | 0 |
| `eligibility_rules.offering_id → program_offerings` | **0** | 134 (`institution_or_level_wide`) |
| `admission_cycles.institution_id → institutions` | **0** | 0 |
| `admission_cycles.offering_id → program_offerings` | **0** | 55 (institution-wide) |
| `fee_schedules.institution_id → institutions` | **0** | 0 |
| `fee_schedules.offering_id → program_offerings` | **0** | 124 (institution-wide) |
| `fee_components.schedule_id → fee_schedules` | **0** | 0 |
| `scholarships.institution_id → institutions` | **0** | 0 |
| `program_accreditations.accreditation_body_id → accreditation_bodies` | **0** | 0 |
| `program_accreditations.matched_institution_id → institutions` | **0** | **4,576** (unmatched colleges/institutes) |
| `program_accreditations.matched_campus_id → campuses` | **0** | — |
| `qualifications.matched_institution_id → institutions` | **0** | **11** (unmatched raw names) |
| `qualifications.matched_campus_id → campuses` | **0** | — |
| `recognition_records.institution_id / campus_id` | **0** | 285 institution-level (`campus_id = NULL`) |
| `fact_verifications.source_id → sources` | **0** | — |
