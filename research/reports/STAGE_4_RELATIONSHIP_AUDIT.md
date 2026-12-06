# Stage 4 — Entity Relationship Audit

## 1. End-to-End Hierarchy Verification

| Relationship Edge | Expected Cardinality | Observed Result | Integrity Status |
| :--- | :--- | :--- | :--- |
| `institutions` → `campuses` (`parent_institution_id`) | `1 : N` | 215 campuses linked to `institutions.record_id` (`0` orphan FKs) | PASS |
| `institutions` → `programs` (`institution_id`) | `1 : N` | 3,152 programs across 20 pilot institutions (`0` orphan FKs) | PASS |
| `campuses` → `programs` (`campus_id`) | `1 : N` (nullable for main campus) | `0` populated `campus_id` values; `3,152` blank | **GAP (Explained Below)** |
| `programs` → `program_offerings` (`program_id`) | `1 : N` (distinct offerings per campus/mode/shift) | `3,152 : 3,152` (`0` orphan FKs, strict `1:1`) | **STRUCTURAL FLATTENING** |
| `program_offerings` → `eligibility_rules` (`offering_id`) | `1 : N` (or institution-level) | 48 linked to `offering_id`; 134 unlinked (institution/level-wide) | PASS (with modeling note) |
| `program_offerings` → `admission_cycles` (`offering_id`) | `1 : N` (or institution-level) | 6 linked to `offering_id`; 55 institution-wide | PASS |
| `program_offerings` → `fee_schedules` (`offering_id`) | `1 : N` (or institution-level) | 669 linked to `offering_id`; 124 institution/category-wide | PASS |
| `institutions` → `scholarships` (`institution_id`) | `1 : N` | 226 scholarships across 20 pilot institutions (`0` orphan FKs) | PASS |
| `accreditation_bodies` → `program_accreditations` | `1 : N` | 10,788 records linked to 16 bodies (`0` orphan FKs) | PASS |
| `institutions` → `qualifications_hec_level7_8` | `1 : N` (nullable for unmatched) | `0` invalid `matched_institution_id` | PASS |
| `institutions` / `campuses` ↔ `stage2_entity_crosswalk` | Crosswalk | 4,518 composite tuples (`1,929` affiliated/college + `513` unresolved remain unlinked) | PASS |

## 2. Investigation: Why Stage 3 Has `3,152` Programs = `3,152` Offerings (`1:1`) and `0` `campus_id`s

Inspection of `stage3_compile_results.py`, `programs.csv`, and `program_offerings.csv` confirmed two root causes:

1. **Compiler 1:1 Generation:** `stage3_compile_results.py` (`process_file()`) emits one `programs.csv` row and one `program_offerings.csv` row per JSON item in `programs[]`, rather than deduplicating `(institution_id, official_title)` into `programs.csv` and fanning out campus/mode/shift variants into `program_offerings.csv`.
2. **Duplicate `(institution_id, official_title, campus_id)` Keys (`316` titles, `558` extra rows):**  
   Across 8 multi-campus pilot universities (`113b2d5c` COMSATS [57], `e4b57497` Riphah [86], `b5550ead` NUML [59], `498df844` FAST-NUCES [36], `76bece51` Air [27], `7a975345` UET Peshawar [23], `3f29d034` UET Lahore [23], `ab9debd3` Punjab [5]), the same degree title appears once per campus in JSON, but because `campus_id` resolved to `""` on all 3,152 rows, they appear as duplicate `(institution_id, official_title, "")` keys.
3. **Why `campus_id` Was Blank on All 3,152 Rows:**
   - Stage 1 `campuses.csv` stores **sub-campuses/study centers only**; main campuses are represented by the parent row in `institutions.csv` and have no UUID in `campuses.csv`.
   - `load_campuses_index()` in `stage3_compile_results.py` only performed exact lowercase matching on `campuses.official_name` / `normalized_name`, failing to match city/campus strings like `"Lahore"` or `"Gujranwala Campus"` against `"University of the Punjab — Gujranwala"`.

**Stage 5 Recommendation:** During PostgreSQL ETL, create a canonical main-campus row per institution in `campuses` (or map `campus_id` explicitly), resolve sub-campus strings via controlled crosswalk, and collapse the 558 duplicate `programs` rows into true `program` (`~2,594`) → `program_offerings` (`3,152`) `1:N` relationships.

## 3. Investigation: Eligibility Coverage Across `3,152` Programs (`182` Rules)

- **Why 182 rules cover 3,152 programs:** Universities publish faculty/level-wide eligibility criteria (e.g., general HSSC ≥ 50% or 60% for Engineering, 16-year ≥ 2.00 CGPA for MS) rather than 3,152 unique per-program rules.
- **Breakdown:** `48` rules are directly linked to an `offering_id` (across 10 institutions, led by COMSATS and KIU), while `134` rules are institution-wide or level-wide (`offering_id = ""`, missing an `institution_id` FK column in `eligibility_rules.csv`!).
- **Critical Modeling Gap:** Because `eligibility_rules.csv` lacks an `institution_id` column, the `134` rules with `offering_id = ""` can currently only be traced back to an institution via their `source_url` domain or Stage 3 JSON origin. Adding `institution_id` (and `program_level_scope`) to `eligibility_rules` is required before Stage 5 import.
- **Institution Coverage Gap:** 19 of 20 pilot institutions have ≥ 1 eligibility rule in Stage 3 JSONs (`COMSATS`: 87, `KIU`: 49, remaining 17: 1–4 rules each); **P20 MUET has 0 rules** due to Cloudflare 403 blocking.
