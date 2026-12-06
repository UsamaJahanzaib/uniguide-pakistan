# Stage 7 — Controlled Import Execution Report

**Importer:** [stage6c_importer.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/etl/stage6c_importer.py) (`ControlledETLImporter`)  
**Target Database:** `uniguide_test_6b` (`PostgreSQL 16.6`)

## Execution Sequence
1. **Clean Initialization & Migration:** `uniguide_test_6b` recreated and upgraded via `alembic upgrade head` (`0001_stage6b_baseline` → `0002_stage6c_public_views` → `0003_stage6d2_scholarships`).
2. **Pre-Import Backup:** `pg_dump` saved to `scratch/uniguide_test_6b_pre_import.sql`.
3. **Dry-Run Execution (`dry_run=True, strict_scope=True`):**
   - `committed = False`, `reconciliation_passed = True`.
   - Post-dry-run table counts verified `0` across all `17` tables.
4. **Live Controlled Import (`dry_run=False, default_pub_state='draft', strict_scope=True`):**
   - All `17` tables imported in dependency order inside one transaction.
   - `30,404` total rows inserted, `0` updated, `0` unchanged, `0` rejected, `0` conflicts.
   - All publishable records remain in `publication_state = 'draft'`.
   - All `226` scholarships have `is_ongoing = NULL`.
   - All `4,607` valid nullable unresolved relationships (`20` `program_offerings.campus_id`, `4,576` `program_accreditations.matched_institution_id`, `11` `qualifications.matched_institution_id`) preserved as `NULL` and reported.
