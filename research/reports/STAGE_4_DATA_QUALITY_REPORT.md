# Stage 4 — Data Quality & Structural Validation Report

**Validation Engine:** `stage4_audit_engine.py`  
**Machine-Readable Results:** [stage4_validation_results.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/stage4_validation_results.json)  
**Checks Executed:** 24 (`23 PASS`, `1 FAIL`)

## 1. Automated Validation Summary

| Check | Status | Result Detail |
| :--- | :--- | :--- |
| `pk_unique:institutions.csv` | PASS | 285/285 unique `record_id` |
| `pk_unique:campuses.csv` | PASS | 215/215 unique `record_id` |
| `pk_unique:accreditation_bodies.csv` | PASS | 16/16 unique `record_id` |
| `pk_unique:qualifications_hec_level7_8.csv` | PASS | 4,734/4,734 unique `record_id` |
| `pk_unique:program_accreditations.csv` | PASS | 10,788/10,788 unique `record_id` |
| `pk_unique:stage2_entity_crosswalk.csv` | PASS | 4,518/4,518 unique composite keys |
| `pk_unique:programs.csv` | PASS | 3,152/3,152 unique `program_id` |
| `pk_unique:program_offerings.csv` | PASS | 3,152/3,152 unique `offering_id` |
| `pk_unique:eligibility_rules.csv` | PASS | 182/182 unique `rule_id` |
| `pk_unique:admission_cycles.csv` | PASS | 61/61 unique `cycle_id` |
| `pk_unique:fee_schedules.csv` | PASS | 793/793 unique `schedule_id` |
| `pk_unique:scholarships.csv` | PASS | 226/226 unique `scholarship_id` |
| `stage1_unique_institution_slugs` | PASS | 285/285 unique slugs |
| `stage1_campus_parent_fk` | PASS | 0 invalid `parent_institution_id` |
| `stage1_campus_normalized_key_unique` | PASS | 215/215 unique `(parent_institution_id, normalized_name)` |
| `stage1_sc_ssc_not_recognized` | PASS | 0 `study_center`/`student_support_center` marked `recognized` |
| `stage2_fk_integrity` | PASS | `bad_qual_inst=0`, `bad_acc_body=0`, `bad_acc_inst=0` |
| `stage3_fk_integrity` | PASS | `bad_p_inst=0`, `bad_p_camp=0`, `bad_o_prog=0`, `bad_e_off=0`, `bad_a_off=0`, `bad_f_off=0`, `bad_s_inst=0` |
| `stage3_fee_numerics_and_currency` | PASS | `neg_or_invalid_fees=0`, `bad_currency=0` (`PKR`: 791, `USD`: 2) |
| `stage3_eligibility_percentages` | PASS | `invalid_percentages=0` (all in 0–100) |
| `stage3_admission_dates_iso` | PASS | `invalid_dates=0` |
| `all_urls_well_formed` | **FAIL** | `malformed_urls=4` (rows 1295–1296 in `programs.csv` & `program_offerings.csv`) |
| `enum_consistency_stage1_stage3` | PASS | `invalid_enum_values=0` |
| `stage2_publication_safety_statuses` | PASS | `pnmc_fake_marked_official=0`, `naeac_not_accredited=54` |

## 2. Stage 1 Remediation Executed (Logged in `STAGE_4_CHANGE_LOG.csv`)

1. **Study Center / Student Support Center Reclassification (`34` rows):**  
   In `campuses.csv`, 15 `study_center` rows (Virtual University) and 19 `student_support_center` rows (Sarhad University) were erroneously labeled `hec_recognition_status = recognized`. All 34 were reclassified to `not_applicable`, with every change recorded in [STAGE_4_CHANGE_LOG.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/conflicts/STAGE_4_CHANGE_LOG.csv).
2. **Campus Key Disambiguation (`8` colliding keys spanning `23` rows):**  
   Eight `(parent_institution_id, normalized_name)` groups collided (UoS Faisalabad [2], Sarhad Mardan [2], Sarhad Islamabad [5], Sarhad Abbottabad [3], Sarhad Dir Lower [2], Sarhad Swat [2], Iqra Islamabad [2], Iqra Karachi [5]). All 23 `normalized_name` values were disambiguated with site qualifiers while preserving `official_name` untouched.
3. **Preston University Shared Website Verification:**  
   `Preston University, Karachi` (`a78652f6`, `suspended`, `needs_review`) and `Preston University, Kohat` (`24f0dad1`, `active`, `needs_review`) both list `http://www.preston.edu.pk`. Both `record_id`s are kept distinct; `a78652f6` is blocked from active publication, and `24f0dad1` remains `needs_review` until HEC clarifies campus-level charter scope.
4. **Institution Type Classification (`59` rows):**  
   59 rows in `institutions.csv` carry `institution_type = classification_pending` (non-university DAIs/institutes pending manual charter-type classification). Retained explicitly rather than guessed.

## 3. Failed & Warning Data Quality Findings

1. **Failed Check — Malformed Scraped URLs (`4` field occurrences across `2` programs):**  
   `programs.csv` rows 1295–1296 (`official_program_url`) and `program_offerings.csv` rows 1295–1296 (`official_url`) contain `'http://School of Social Sciences &amp; Humanities'`. Left untouched in normalized CSVs so no data is silently altered; flagged for Stage 5 ETL cleanup.
2. **HEC Detail URLs with Spaces (`11` rows):**  
   11 rows in `institutions.csv` (`detail_source_url`) contain unencoded spaces on `www.hec.gov.pk/english/universities/Pages/...` (e.g. `Al-Ghazali University.aspx`). These should be percent-encoded during Stage 5 import.
3. **Placeholder / Generic Websites in `institutions.csv` (`2` flagged rows):**  
   - `9656728e` (Benazir Bhutto Shaheed University of Technology & Skill Development, Khairpur Mirs, `needs_review`): `https://www.under%20process.pk/`  
   - `8e6a7b08` (Hyderabad Institute for Technology & Management Sciences, `needs_review`): `http://www.hec.gov.pk`
4. **Empty Schema Columns:**  
   - `institutions.csv`: `degree_awarding_status` is empty on all 285 rows.  
   - `program_offerings.csv`: `admission_status` is empty on all 3,152 rows (tracked in `admission_cycles.csv`).  
   - `admission_cycles.csv`: `cycle_name` is empty on all 61 rows (`intake_name` holds the cycle label).
