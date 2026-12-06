# Stage 9B — Regression & Security Test Report (`STAGE_9B_REGRESSION_REPORT.md`)

**Date:** 2026-12-03  
**Backup Taken Before Changes:** `uniguide_test_6b_pre_stage9b.sql` (`11,737,935` bytes)

---

## 1. New Operational Security Controls (`stage9b_security_tests.py`)

| Suite / Control | Outcome | Observed Result |
| --- | --- | --- |
| JWT & Secret Management (`5` cases) | **PASS** | Missing/default/short secrets rejected in `production`; valid `>= 32`-char secret accepted; dev default accepted in `development` |
| CORS Security (`4` cases) | **PASS** | Wildcard `"*"` rejected; `https://uniguide.pk` allowed with credentials; `https://evil.example.com` omitted; `DELETE` preflight `400` |
| API Rate Limiting (`8` cases) | **PASS** | `/health` exempt (`200`); all `6` buckets (`auth_login`, `auth_mfa`, `auth_refresh`, `public_compare`, `public_read`, `admin_write`) enforce `429` + `Retry-After`; window expiry recovers |
| PostgreSQL `uniguide_app` Role (`9` cases) | **PASS** | Non-superuser; `SELECT/INSERT/UPDATE` allowed; `DELETE`, `CREATE`, `ALTER`, `alembic_version` write blocked; `SET LOCAL ROLE uniguide_public_ro` works & blocks `users` |
| Clean Empty-DB Upgrade (`0001 -> 0005`) | **PASS** | Executed cleanly on `uniguide_stage9b_disposable` (dropped after test) |

---

## 2. Stage 8A & Stage 8B Regressions

| Regression Suite | Target | Outcome | Observed Result |
| --- | --- | --- | --- |
| **Stage 8A E2E (`stage8a_e2e.py`)** | `uniguide_test_6b` (synthetic records + cleanup) | **PASS** | Exit code `0`; all 6 scenarios passed (`submission: 201`, `two-person approve: 403/200`, `publish: 200`, `reject: 200`, `versioning: Islamabad -> Lahore`, `negative: 401/422/409`) |
| **Stage 8B Concurrency & Governance (`stage8b_audit.py`)** | `uniguide_stage8b_disposable` | **PASS** | Exit code `0`; `compare_metadata_diffs_count: 0`, `STALE_REVISION_CONFLICT: 409`, `concurrent_approve: [200, 409]`, `concurrent_publish: [200, 409]`, `audit_delete_blocked_by_trigger: true` |

---

## 3. Dataset Preservation Verification (`uniguide_test_6b`)

Verified after all migrations and regressions:
- `alembic_version`: `0005_stage9b_app_role`
- `institutions`: `285` (`285` `draft`, `0` published in `published_institutions`, `0` public list results)
