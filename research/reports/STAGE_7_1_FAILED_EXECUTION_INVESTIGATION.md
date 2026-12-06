# Stage 7.1 — Audit 1: Failed First Execution Investigation

**Inspected Artifacts:** `task-1582.log`, `task-1587.log`, `scratch/stage7_execute.py`, `scratch/stage7_results.json`, `scratch/uniguide_test_6b_pre_import.sql`.

1. **Exact Reason `task-1582` Exited with Code 1:**  
   In Step 7b (the rolled-back Public API smoke test), `stage7_execute.py` executed `UPDATE institutions SET publication_state = 'published'` without setting `approved_by` and `approved_at`. PostgreSQL 16.6 rejected the statement with `CheckViolation: new row for relation "institutions" violates check constraint "chk_inst_approval_metadata"`.
2. **Did `task-1582` Make Any Committed Database Changes to `uniguide_test_6b`?**  
   Yes — Steps 1–5 (clean `DROP/CREATE DATABASE`, `alembic upgrade head`, `pg_dump` pre-import backup, `dry_run=True`, and `ControlledETLImporter(..., dry_run=False)`) committed the `30,404` `draft` rows before Step 7b failed. Step 7b's `sim_db` transaction was never committed and rolled back on exception.
3. **Did `task-1587` Start from a Clean State?**  
   **Yes.** `stage7_execute.py` unconditionally executed `DROP DATABASE IF EXISTS uniguide_test_6b; CREATE DATABASE uniguide_test_6b;` and `alembic upgrade head` at the start of `task-1587`, wiping any prior state cleanly before running the import.
4. **Were Any Duplicate, Partial, or Conflicting Records Created?**  
   **No.** Audit 2 independently verified `0` duplicate PKs, `0` missing PKs, and `0` unexpected PKs across all `17` tables (`30,404` = `30,404`).
5. **Was the Backup Taken Before Any Committed Import?**  
   **Yes.** `pg_dump` ran in Step 3 immediately after `alembic upgrade head` and before `dry_run` or live import.
6. **Can the Backup Be Restored to a Separate Disposable Database?**  
   **Yes.** Verified in Audit 6 (`uniguide_backup_restore_test`, `restore_rc = 0`, all `17` tables `= 0`).

**Audit 1 Status:** **PASS**
