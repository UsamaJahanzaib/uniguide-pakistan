# Stage 9C.1 — Independent Database Preservation Audit (`STAGE_9C_1_DATABASE_PRESERVATION_AUDIT.md`)

**Date:** 2026-12-03  
**Script Executed:** `stage9c1_db_preservation.py` (read-only SQL queries, exit code `0`)  
**Target Database:** `uniguide_test_6b`  
**Alembic Revision:** `0005_stage9b_app_role`

---

## 1. All 17 Imported Table Counts (Verified Against Stage 7 Reconciliation)

| # | Table | Verified Row Count |
| ---: | --- | ---: |
| 1 | `sources` | `1,605` |
| 2 | `accreditation_bodies` | `16` |
| 3 | `institutions` | `285` |
| 4 | `campuses` | `500` |
| 5 | `departments` | `726` |
| 6 | `programs` | `2,621` |
| 7 | `program_offerings` | `3,152` |
| 8 | `eligibility_rules` | `182` |
| 9 | `admission_cycles` | `61` |
| 10 | `fee_schedules` | `793` |
| 11 | `fee_components` | `2,562` |
| 12 | `scholarships` | `226` |
| 13 | `qualifications` | `4,734` |
| 14 | `program_accreditations` | `10,788` |
| 15 | `recognition_records` | `500` |
| 16 | `fact_verifications` | `285` |
| 17 | `change_log` | `1,368` |
| **Total** | **All 17 Stage 5 Tables** | **`30,404`** |

---

## 2. Publication State & Public Views Verification

- `institutions.publication_state`: `{"draft": 285}` (`0` `submitted`, `0` `approved`, `0` `published`).
- All `12` `published_*` views (`published_institutions`, `published_campuses`, `published_programs`, `published_program_offerings`, `published_accreditations`, `published_current_admissions`, `published_historical_admissions`, `published_current_fee_schedules`, `published_historical_fee_schedules`, `published_scholarships`, `published_eligibility_rules`, `published_fee_components`) return **`0`** rows.

---

## 3. Verdict

**PASS** — `uniguide_test_6b` is 100% preserved at `0005_stage9b_app_role` with `30,404` total imported rows, `285` `draft` institutions, and `0` published records.
