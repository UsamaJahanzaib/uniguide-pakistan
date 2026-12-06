# Stage 15.3 — Security and Isolation Audit (`STAGE_15_3_SECURITY_AND_ISOLATION_AUDIT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.3 — Preview Mode Security & Isolation Verification  
**Date:** 2026-12-05  

---

## 1. Isolation Controls Verified

| Control | Implementation | Verification |
| :--- | :--- | :--- |
| Disabled by default | `Settings.enable_preview_mode: bool = False`, `ENV.ENABLE_PREVIEW_MODE` defaults to `false` | `test_preview_disabled_by_default` (`GET /api/v1/preview/universities` -> `404`), `stage15_3_preview.test.mjs` |
| Fail-closed in production | `Settings.validate_production_security()` & `resolveEnv()` reject `ENABLE_PREVIEW_MODE=true` or `PREVIEW_DATABASE_URL` when `APP_ENV=production` | `test_preview_rejected_in_production`, `stage15_3_preview.test.mjs` |
| Ordinary `/api/v1/public/*` unaffected | `/public/*` always uses `get_public_db()` (`DATABASE_URL` = `uniguide_test_6b`) and `view_prefix="published_"` | Live HTTP check: `GET /api/v1/public/universities` -> `200 {"items":[],"total":0,...}` while `/api/v1/preview/universities` -> `200` (`total: 285`) |
| Read-only DB role enforcement | `get_preview_db()` executes `SET LOCAL ROLE uniguide_public_ro;` and rolls back on close | `test_preview_api_full_dataset_and_public_isolation` (`UPDATE institutions` raises permission error) |
| Separate snapshot database | `uniguide_preview_dev` cloned via `pg_dump`/`psql` from `uniguide_test_6b` | `uniguide_test_6b` unchanged (`285` `draft`, `0` published rows) |
| No credentials exposed | No `researcher`, `reviewer`, or `admin` credentials created, activated, or exposed | `users` remains `14` inactive accounts |
