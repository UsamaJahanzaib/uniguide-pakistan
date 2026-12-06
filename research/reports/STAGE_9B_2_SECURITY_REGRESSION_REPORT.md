# Stage 9B.2 — Security Regression Report (`STAGE_9B_2_SECURITY_REGRESSION_REPORT.md`)

**Date:** 2026-12-03  
**Test Suites Executed After Final Stage 9B.2 Edits:**
1. `stage8a_e2e.py` (exit code `0`)
2. `stage8b_audit.py` (exit code `0`)
3. `stage9b_security_tests.py` (exit code `0`)

---

## 1. Regression Results (Tests 15–16)

| Suite | Outcome | Observed Evidence |
| --- | --- | --- |
| **Stage 8A Publication E2E (`stage8a_e2e.py`)** | **PASS** | All 6 scenarios passed (`submission: 201`, `two-person approve: 403/200`, `publish: 200`, `reject: 200`, `versioning: Islamabad -> Lahore`, `negative: 401/422/409`); `real_inst_total: 285`, `real_inst_draft: 285`, `pub_view_after: 0` |
| **Stage 8B Concurrency & Governance (`stage8b_audit.py`)** | **PASS** | `compare_metadata_diffs_count: 0`, `STALE_REVISION_CONFLICT: 409`, `concurrent_approve: [200, 409]`, `concurrent_publish: [200, 409]`, `audit_delete_blocked_by_trigger: true` |
| **Stage 9B Operational Security (`stage9b_security_tests.py`)** | **PASS** | JWT secret validation (`5/5`), CORS (`4/4`), `uniguide_app` PostgreSQL role privileges (`9/9`), and all `6` rate-limit buckets + window recovery passed; `uniguide_test_6b` at `0005_stage9b_app_role` (`285` `draft`, `0` published) |
