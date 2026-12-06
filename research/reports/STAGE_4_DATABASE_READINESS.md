# Stage 4 — Database Readiness Assessment

**Target Schema:** [UNIVERSITY_DATA_SCHEMA.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/UNIVERSITY_DATA_SCHEMA.md)  
**Verdict:** **READY FOR STAGE 5 STAGING ETL WITH PRE-IMPORT TRANSFORMATIONS** (Not ready for raw direct `COPY` without ETL normalization).

## 1. Schema Mapping & Gap Analysis

| Target PostgreSQL Table | Stage 1–3 Source File | Readiness | Required Pre-Import ETL Transformation |
| :--- | :--- | :--- | :--- |
| `institutions` | `institutions.csv` (285) | High | Percent-encode 11 HEC `detail_source_url` spaces; map `classification_pending` (59) & blank `degree_awarding_status`; load `institution_aliases` from Stage 1/2 aliases. |
| `campuses` | `campuses.csv` (215) | High (Remediated) | **Synthesize 285 main-campus rows** (one per institution) so `program_offerings.campus_id` can reference main campuses cleanly; retain 215 sub-campus/study-center rows. |
| `departments` | Derived from `programs.csv` | Medium | Extract distinct `(institution_id, department_name)` pairs; generate `department_id` UUIDs (currently inline text in `programs.csv`). |
| `qualifications` | `qualifications_hec_level7_8.csv` (4,734) | High | Load as `hec_level_7_8_noc` records; link `matched_institution_id` / `matched_campus_id`. |
| `programs` & `program_offerings` | `programs.csv` (3,152) & `program_offerings.csv` (3,152) | **Medium (Needs Refactor)** | Deduplicate 558 multi-campus duplicate `(institution_id, official_title)` rows into `~2,594` canonical `programs`; resolve `campus_id` onto all `3,152` `program_offerings`; fix 2 malformed URLs (rows 1295–1296). |
| `eligibility_rules` | `eligibility_rules.csv` (182) | **Medium (Needs FK)** | Add `institution_id` column (backfilled from Stage 3 JSON origin) for the 134 institution/level-wide rules where `offering_id` is NULL. |
| `admission_cycles` | `admission_cycles.csv` (61) | High | Copy `intake_name` → `cycle_name` where `cycle_name` is blank; backfill `institution_id` cleanly. |
| `fee_schedules` & `fee_components` | `fee_schedules.csv` (793) | High | Map flat fee columns (`tuition_fee_per_semester`, `admission_fee_one_time`, etc.) into `fee_schedules` + normalized `fee_components` child rows. |
| `scholarships` | `scholarships.csv` (226) | High | Direct import; `scholarship_programs` junction table starts empty until program-specific scholarship mapping. |
| `accreditation_bodies` | `accreditation_bodies.csv` (16) | High | Direct import. |
| `program_accreditations` | `program_accreditations.csv` (10,788) | High | Direct import; preserve `status_normalized`, `batch_from`/`to`, `session_start`/`end`, and `verification_status`. |
| `sources`, `fact_verifications`, `change_log` | Stage 1–4 logs & `STAGE_4_CHANGE_LOG.csv` | High | Seed `change_log` from `STAGE_4_CHANGE_LOG.csv` (57 rows) and `sources` from Stage 1–3 source registers. |
| `disciplines`, `rankings`, `facilities`, `users` | N/A | Deferred | Populate `disciplines` taxonomy in Stage 5; `rankings`, `facilities`, `users` deferred to application/post-MVP stages. |

## 2. Recommended Stage 5 Import Sequence (Dependency Order)

1. `sources` & `accreditation_bodies` (16)
2. `institutions` (285) & `institution_aliases`
3. `campuses` (285 synthesized main campuses + 215 Stage 1 sub-campuses/centers = 500)
4. `departments` (derived from Stage 3) & `disciplines`
5. `programs` (deduplicated) & `program_offerings` (3,152 with resolved `campus_id`)
6. `eligibility_rules` (182, with backfilled `institution_id`), `admission_cycles` (61), `fee_schedules` (793) → `fee_components`, `scholarships` (226)
7. `qualifications` (4,734 HEC Level 7–8 NOCs) & `program_accreditations` (10,788)
8. `recognition_records`, `fact_verifications`, `change_log` (`STAGE_4_CHANGE_LOG.csv`), and `stage2_entity_crosswalk` (staging table)
