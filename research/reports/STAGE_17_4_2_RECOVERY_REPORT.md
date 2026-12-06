# Stage 17.4.2 — Controlled Database Recovery Report

**Date:** 2026-12-05  
**PostgreSQL Instance:** `PostgreSQL 16.6, compiled by Visual C++ build 1942, 64-bit` on `127.0.0.1:55432`

---

## 1. Pre-Recovery Safety Checks
- **Snapshot Verified:** `scratch/uniguide_test_6b_stage15_3_snapshot.sql` (`11,754,575` bytes, `Dumped from database version 16.6`).
- **Snapshot SHA-256:** `BAACA0A34A131ABC22B243D7C0B87636C0BB633BE9472D8E984D3363E2ABDE08`.
- **Pre-Recovery Backup Created:** `scratch/uniguide_test_6b_pre_stage17_4_2_recovery.sql` (preserving the 336-row overwritten state prior to restore).
- **Active Connections Check:** Confirmed only 1 idle `uniguide_app` connection (`ROLLBACK`), zero active writes.

---

## 2. Recovery Verification (`uniguide_test_6b`)
Restored strictly into `uniguide_test_6b` via `psql -v ON_ERROR_STOP=1` (exit code `0`):
- **Alembic Version:** `0005_stage9b_app_role`
- **Base Tables:** `25` (`24` domain/auth tables + `alembic_version`)
- **Total Rows:** `30,486` domain rows (`30,487` including `alembic_version`)
- **Institutions:** `285` total (`285` `draft`, `0` `published`)
- **Programs:** `2,621` | **Program Offerings:** `3,152` | **Eligibility Rules:** `182`
- **Published Views (`12` views):** `0` rows in every `published_*` view
- **Foreign-Key Integrity:** `0` orphan `programs`, `0` orphan `program_offerings`, `0` orphan `eligibility_rules`
- **`uniguide_preview_dev` Untouched:** `25` base tables, `30,487` total rows, `285` `draft`, `0` `published`.
