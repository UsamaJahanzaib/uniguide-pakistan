# Stage 5 — Staging Schema Mapping (`UNIVERSITY_DATA_SCHEMA.md`)

| Staging File (`research/staging/data/`) | Target SQL Table | PK | Key FKs & Constraints | Stage 5 Transformation Notes |
| :--- | :--- | :--- | :--- | :--- |
| `institutions.csv` | `institutions` | `record_id` | `UNIQUE(slug)` | `285` rows; 11 HEC `detail_source_url` spaces percent-encoded; `operational_status` & `verification_status` preserved independently. |
| `campuses.csv` | `campuses` | `record_id` | `FK(parent_institution_id) -> institutions`, `UNIQUE(parent_institution_id, normalized_name)` | `285` synthesized main campuses + `215` Stage 1 sub-campuses/centers = `500` rows. |
| `departments.csv` | `departments` | `department_id` | `FK(institution_id) -> institutions`, `UNIQUE(institution_id, normalized_name)` | Extracted from distinct `(institution_id, department_name)` in Stage 3 `programs.csv`. |
| `programs.csv` | `programs` | `program_id` | `FK(institution_id) -> institutions`, `FK(department_id) -> departments` | Deduplicated from `3,152` raw rows into canonical programs (`~2,594` rows); 2 NUST malformed URLs set to `NULL`. |
| `program_offerings.csv` | `program_offerings` | `offering_id` | `FK(program_id) -> programs`, `FK(campus_id) -> campuses`, `FK(institution_id) -> institutions` | All `3,152` offerings preserved with resolved `campus_id` and canonical `program_id`; 2 NUST malformed `official_url`s set to `NULL`. |
| `eligibility_rules.csv` | `eligibility_rules` | `rule_id` | `FK(institution_id) -> institutions`, `FK(offering_id) -> program_offerings` (nullable) | `182` rules; `institution_id` added and backfilled for all `134` institution/level-wide rules. |
| `admission_cycles.csv` | `admission_cycles` | `cycle_id` | `FK(institution_id) -> institutions`, `FK(offering_id) -> program_offerings` (nullable) | `61` rows; blank `cycle_name` populated from `intake_name`. |
| `fee_schedules.csv` | `fee_schedules` | `schedule_id` | `FK(institution_id) -> institutions`, `FK(offering_id) -> program_offerings` (nullable) | `793` rows preserved with original `academic_session` and `currency`. |
| `fee_components.csv` | `fee_components` | `component_id` | `FK(schedule_id) -> fee_schedules` | Unpivoted non-null fee amounts (`tuition_per_semester`, `tuition_annual`, `registration_one_time`, `admission_one_time`, `security_deposit_refundable`, `hostel_per_semester`, `other_fee`). |
| `scholarships.csv` | `scholarships` | `scholarship_id` | `FK(institution_id) -> institutions` | `226` rows preserved. |
| `accreditation_bodies.csv` | `accreditation_bodies` | `record_id` | `UNIQUE(authority_code)` | `16` rows preserved. |
| `program_accreditations.csv` | `program_accreditations` | `record_id` | `FK(accreditation_body_id) -> accreditation_bodies`, `FK(matched_institution_id) -> institutions` (nullable), `FK(matched_campus_id) -> campuses` (nullable) | `10,788` rows preserved with all safety flags (`fake_unrecognized`, `not_accredited`, `expired`, `suspended_or_stopped`). |
| `qualifications.csv` | `qualifications` | `record_id` | `FK(matched_institution_id) -> institutions` (nullable), `FK(matched_campus_id) -> campuses` (nullable) | `4,734` HEC Level 7–8 NOC records preserved (`qualification_scope = hec_level_7_8_noc`). |
| `recognition_records.csv` | `recognition_records` | `recognition_id` | `FK(institution_id) -> institutions`, `FK(campus_id) -> campuses` (nullable) | Derived from Stage 1 `institutions` + `campuses` recognition/charter statuses. |
| `sources.csv` | `sources` | `source_id` | `UNIQUE(source_url, authority_name)` | Deduplicated provenance registry across Stage 1–3 URLs. |
| `fact_verifications.csv` | `fact_verifications` | `verification_id` | `FK(source_id) -> sources` (nullable) | Summary verification records for Stage 1–4 audits. |
| `change_log.csv` | `change_log` | `change_id` | — | Combined Stage 4 (`57` rows) + Stage 5 ETL (`STAGE_5_ETL_CHANGE_LOG.csv`) audit trail. |
