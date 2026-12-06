# Stage 15.3 — Preview Data Reconciliation (`STAGE_15_3_PREVIEW_DATA_RECONCILIATION.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.3 Phase 2 — Isolated Preview Database Reconciliation  
**Date:** 2026-12-05  

---

## 1. Snapshot Origin & Isolation

- **Source Database:** `uniguide_test_6b` (`127.0.0.1:55432`, Alembic `0005_stage9b_app_role`)
- **Snapshot File:** `uniguide_test_6b_stage15_3_snapshot.sql` (`11,754,575` bytes, created via `pg_dump --format=p`)
- **Isolated Preview Database:** `uniguide_preview_dev` (`127.0.0.1:55432`, restored with `psql -v ON_ERROR_STOP=1`)
- **Separation Guarantee:** `uniguide_preview_dev` is a completely separate PostgreSQL database. `uniguide_test_6b` remains unmodified (`285` `draft` institutions, `0` rows in all `12` `published_*` views).

---

## 2. Table-by-Table Row Count Reconciliation

- **PostgreSQL Tables (`pg_tables`, `public` schema):** `25` (`24` application tables + `alembic_version`)
- **Source Total Rows (`uniguide_test_6b`):** `30,487` (`30,486` application rows + `1` `alembic_version` row)
- **Preview Total Rows (`uniguide_preview_dev`):** `30,487`
- **Row Mismatches:** **`0`**
- **Foreign-Key / Primary-Key Integrity:** All primary keys, foreign keys, `publication_state = 'draft'`, `verification_status`, `operational_status`, `hec_recognition_status`, `source_url`, and `retrieved_at` values were preserved identically.

---

## 3. Preview View Row Counts (`uniguide_preview_dev`, `uniguide_public_ro`)

| Preview View | Row Count | Notes / Honest Governance Preservation |
| :--- | :---: | :--- |
| `preview_institutions` | **285** | Includes `267` `official_listed`/`active`, `13` `needs_review`/`active`, `5` `needs_review`/`suspended` |
| `preview_campuses` | **500** | Includes `125` `recognized` sub-campuses, `20` `documented_stage3_main_campus`, `260` `unverified_placeholder`, etc. |
| `preview_programs` | **2,621** | All programs across `20` deep-researched institutions |
| `preview_program_offerings` | **3,152** | Preserves `20` `unresolved_campus` (`campus_id IS NULL`) offerings |
| `preview_eligibility_rules` | **182** | Preserves `offering_specific` and `institution_or_level_wide` rules |
| `preview_accreditations` | **10,788** | Preserves `status_normalized`, `needs_review` (`605`), `expired` (`42`), and undated cautions |
| `preview_current_admissions` | **13** | Strictly `open` with valid non-expired `application_deadline_date >= CURRENT_DATE` |
| `preview_historical_admissions` | **48** | Includes `closed`, `upcoming`, `unknown_undated`, `not_announced_or_stale`, and `stale_open_claim` |
| `preview_current_fee_schedules` | **786** | Dated schedules with `session_end_year >= CURRENT_YEAR` |
| `preview_historical_fee_schedules` | **7** | Historical or `undated_uncertain` schedules |
| `preview_fee_components` | **2,562** | Component-level fee items (`PKR`/`USD`) |
| `preview_scholarships` | **226** | Preserves `ongoing`, `closed_or_one_time`, and `unknown` availability |
