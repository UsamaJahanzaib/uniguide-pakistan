# Stage 17.2 — Existing Database & API Field Mapping (`STAGE_17_2_DATABASE_FIELD_MAPPING.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17.2 Part C — Empirical Database & API Audit  
**Date:** 2026-12-05  

---

## 1. Verified Database Reality (`uniguide_test_6b`)

| Table / View | Verified Count | Key Findings & Limitations |
| :--- | :---: | :--- |
| `institutions` / `published_institutions` | `285` (`0` published) | `267` `official_listed`, `13` `needs_review`, `5` `suspended`. Only `20` have deep Stage 3 data; `265` are directory-only. |
| `campuses` / `published_campuses` | `500` (`0` published) | `20` `documented_stage3_main_campus`, `125` `recognized` sub-campuses, `260` `synthesized_main_campus_placeholder`. |
| `programs` / `published_programs` | `2,621` (`0` published) | `1,164` `undergraduate`, `913` `postgraduate`, `360` `doctoral`, `82` `diploma`, `60` `certificate`, `42` `professional`. All `2,621` have `discipline_broad`; `2,102` have `duration_years`. |
| `program_offerings` | `3,152` (`0` published) | `2,386` `verified_main_campus`, `575` `verified_stage1_sub_campus`, `157` `verified_city_site_of_main`, `20` `unresolved_campus` (`campus_id IS NULL`), `14` `virtual_online`. `catalog_status` is `NULL` on all `3,152` rows. |
| `eligibility_rules` | `182` (`0` published) | Across `19` institutions (`48` `offering_specific`, `134` `institution_or_level_wide`, all `official_listed`). `123` have `minimum_marks_percent` (`59` `NULL`); `181` have `entry_test_name`; `85` have `entry_test_minimum`; `38` have `entry_test_weight_percent`. **`structured_criteria` JSONB is JSON `null` (`None`) on sampled rows** — subject compatibility is currently only in free-text `applicant_qualification` (`182`) and `official_wording` (`118`). |
| `admission_cycles` | `61` (`0` published) | `13` `currently_open` (valid deadline) + `48` `historical` (`upcoming`, `closed`, `stale_open_claim`, `unknown_undated`, `not_announced_or_stale`). |
| `qualifications` | `4,734` | `100%` `hec_level_7_8_noc` (HEC MS/MPhil/PhD NOCs) — **NOT** applicant entry qualifications (FSc/ICS/A-Level/DAE). |

---

## 2. Field-Level Mapping Matrix

| Student Input | Existing DB / API Field | Transformation / Evaluation | Availability | Limitation |
| :--- | :--- | :--- | :--- | :--- |
| `qualification` & `subject_group` | `eligibility_rules.applicant_qualification`, `official_wording`, `structured_criteria` | Match against structured rule if populated; else mark subject compatibility `NEEDS_MANUAL_VERIFICATION` / `INSUFFICIENT_INFORMATION` | Partial (`19` institutions, text-only today) | `structured_criteria` is unpopulated; A-Level equivalence not structured |
| `obtained_marks`, `total_marks` | `eligibility_rules.minimum_marks_percent` | Compute `pct = (obtained / total) * 100`; compare `pct >= minimum_marks_percent` | `123 / 182` rules | `59` rules have `NULL` marks; `266` institutions have `0` rules |
| `preferred_degree_query` | `programs.official_title`, `normalized_title`, `discipline_broad`, `level` | Normalized substring / discipline match | `2,621` programs (`20` unis) | `265` institutions have `0` programs |
| `preferred_sector` | `institutions.sector` | Exact match (`public` / `private`) | `285 / 285` | None |
| `preferred_province`, `preferred_city` | `institutions.province_territory`, `institutions.city`, `campuses.*` | Canonical province enum (`ICT`, `Khyber_Pakhtunkhwa`, etc.) + case-insensitive city match | `285 / 285` | Must resolve campus city vs. main university city |
| `entry_test_taken`, `score` | `eligibility_rules.entry_test_name`, `entry_test_minimum`, `entry_test_weight_percent` | Flag condition (`CONDITIONALLY_ELIGIBLE`) when test is required | `181` names / `85` mins | Test name taxonomy varies by university |
| `admission_status` | `published_current_admissions`, `published_historical_admissions` | Attach freshness label (`currently_open`, `closed`, `stale_open_claim`, etc.) | `61` cycles | Most institutions lack current cycle dates |
