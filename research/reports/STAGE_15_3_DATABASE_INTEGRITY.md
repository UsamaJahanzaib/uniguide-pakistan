# Stage 15.3 — Database Integrity Report (`STAGE_15_3_DATABASE_INTEGRITY.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.3 — Source & Preview Database Integrity  
**Date:** 2026-12-05  

---

## 1. Source Database (`uniguide_test_6b`) Pre/Post Comparison

| Metric | Pre-Implementation | Post-Implementation | Delta |
| :--- | :---: | :---: | :---: |
| Database / Alembic | `uniguide_test_6b` / `0005_stage9b_app_role` | `uniguide_test_6b` / `0005_stage9b_app_role` | `0` |
| Tables (`pg_tables`, `public`) | `24` app tables (`+1` `alembic_version`) | `24` app tables (`+1` `alembic_version`) | `0` |
| Total Application Rows | `30,486` | `30,486` | `0` |
| `institutions` (`draft`) | `285` | `285` | `0` |
| All `12` `published_*` Views | `0` rows | `0` rows | `0` |
| `users` (`is_active = False`) | `14` | `14` | `0` |
| `audit_events` | `68` | `68` | `0` |

---

## 2. Isolated Preview Database (`uniguide_preview_dev`)

- **Database Name:** `uniguide_preview_dev` (separate database on `127.0.0.1:55432`)
- **Origin Snapshot:** `uniguide_test_6b_stage15_3_snapshot.sql` (`11,754,575` bytes, `pg_dump --format=p`)
- **Table Count / Total Rows:** `25` PostgreSQL tables (`24` app tables + `alembic_version`), `30,487` total rows (`0` mismatches vs. `uniguide_test_6b`)
- **Referential Integrity:** Restored cleanly with `psql -v ON_ERROR_STOP=1`; all primary keys, foreign keys, `publication_state = 'draft'`, `verification_status`, and `source_url` fields preserved verbatim.
