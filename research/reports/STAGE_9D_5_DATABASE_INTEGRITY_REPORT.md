# Stage 9D.5 — Post-Correction Database Integrity Report (`STAGE_9D_5_DATABASE_INTEGRITY_REPORT.md`)

**Date:** 2026-12-03  
**Database:** `uniguide_test_6b`  
**Alembic Revision:** `0005_stage9b_app_role`  
**Results File:** [STAGE_9D_5_REGRESSION_RESULTS.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_9D_5_REGRESSION_RESULTS.json)

---

## 1. Integrity & Regression Summary

- **Backup & Restore Verification:** Pre-Stage-9D backup `uniguide_test_6b_pre_stage9d.sql` (`11,748,764` bytes) was restored via `psql.exe` (`ON_ERROR_STOP=1`) into `uniguide_stage9d_restore_verify`, confirming `0005_stage9b_app_role` and `30,404` rows across all `17` tables before dropping the disposable DB. *(Note: `pg_restore.exe` was blocked by Windows Application Control `WinError 4551` on this local host, so plain-SQL `pg_dump` + `psql.exe` is the verified local restore path.)*
- **17-Table & FK Integrity:** `30,404` rows across all `17` tables; `0` orphaned FKs (`campuses`, `programs`, `fee_components`).
- **Publication State:** `285` `draft` institutions, `0` published across all `12` `published_*` views.
- **Public Read-Only Role (`uniguide_public_ro`) Verification:**
  - `SELECT` on `published_institutions`: **PASS** (`0` rows)
  - `SELECT` on `users`: **BLOCKED** (`InsufficientPrivilege`)
  - `UPDATE` / `DELETE` / `CREATE TABLE`: **BLOCKED** (`InsufficientPrivilege`)
  - *Defect Fixed During Audit:* `0005_stage9b_app_role.py` `downgrade()` previously revoked cluster-wide `uniguide_public_ro` membership from `uniguide_app` when downgrading disposable DBs; updated `downgrade()` to revoke only database-local privileges and restored `GRANT uniguide_public_ro TO uniguide_app`.
- **Baseline Comparison:** All `30,404` rows remain identical to the Stage 9C/9C.2.1 baseline (`0` approved corrections executed). For the `280` non-pilot institutions, baseline preservation is confirmed via exact `17`-table counts, `draft=285`, `published_views=0`, and `change_log=1,368`.
