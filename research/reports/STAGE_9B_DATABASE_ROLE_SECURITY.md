# Stage 9B — Database Role Security (`STAGE_9B_DATABASE_ROLE_SECURITY.md`)

**Date:** 2026-12-03  
**Migration Added:** [0005_stage9b_app_role.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/alembic/versions/0005_stage9b_app_role.py)

---

## 1. Role Separation Architecture

| Role | Login | Superuser | Purpose | Granted Privileges |
| --- | --- | --- | --- | --- |
| `postgres` (or DBA migration role) | `YES` | `YES` (migrations only) | Alembic schema migrations & maintenance | Full DDL via `MIGRATION_DATABASE_URL` |
| `uniguide_app` | `YES` | `NO` (`NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT`) | FastAPI runtime (`DATABASE_URL`) | `USAGE` on `public`; `SELECT, INSERT, UPDATE` on app tables; `USAGE, SELECT` on sequences; `SET LOCAL ROLE uniguide_public_ro` |
| `uniguide_public_ro` | `NO` | `NO` | Student-facing public read endpoints (`get_public_db()`) | `USAGE` on `public`; `SELECT` strictly on `published_*` views |

- `CREATE` on schema `public` is revoked from `PUBLIC` and `uniguide_app`.
- `INSERT, UPDATE, DELETE, TRUNCATE` on `alembic_version` are revoked from `uniguide_app`.
- `DELETE` and `TRUNCATE` are not granted to `uniguide_app` on any table.

---

## 2. PostgreSQL Privilege Verification Results

Tested via direct `psycopg` connection as `user=uniguide_app` on `uniguide_stage9b_disposable`:

| Privilege Check | Expected | Observed | Status |
| --- | --- | --- | --- |
| `pg_roles.rolsuper` for `uniguide_app` | `false` | `is_superuser: false` | **PASS** |
| `SELECT count(*) FROM institutions` | Allowed | `select_institutions_ok: true` | **PASS** |
| `INSERT` + `UPDATE` on `users` | Allowed | `insert_update_users_ok: true` | **PASS** |
| `DELETE FROM users` | Blocked (`InsufficientPrivilege`) | `delete_users_blocked: true` | **PASS** |
| `CREATE TABLE hack_tbl (id int)` | Blocked (`InsufficientPrivilege`) | `ddl_create_blocked: true` | **PASS** |
| `ALTER TABLE institutions ADD COLUMN x text` | Blocked (`InsufficientPrivilege`) | `ddl_alter_blocked: true` | **PASS** |
| `INSERT INTO alembic_version VALUES ('hack')` | Blocked (`InsufficientPrivilege`) | `alembic_write_blocked: true` | **PASS** |
| `SET LOCAL ROLE uniguide_public_ro; SELECT count(*) FROM published_institutions` | Allowed | `public_ro_view_ok: true` | **PASS** |
| `SET LOCAL ROLE uniguide_public_ro; SELECT count(*) FROM users` | Blocked (`InsufficientPrivilege`) | `public_ro_users_blocked: true` | **PASS** |
