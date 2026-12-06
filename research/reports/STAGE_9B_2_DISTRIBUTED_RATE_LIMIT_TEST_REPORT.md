# Stage 9B.2 — Distributed Rate Limit Test Report (`STAGE_9B_2_DISTRIBUTED_RATE_LIMIT_TEST_REPORT.md`)

**Date:** 2026-12-03  
**Command Executed:** `python -u stage9b2_tests.py` (exit code `0`)  
**Redis Server:** Portable `redis-server.exe` (`5.0.14.1`) on `127.0.0.1:56379`  
**Workers:** Independent Uvicorn processes on `127.0.0.1:8101`, `8102`, `8103` (`--no-proxy-headers`)

---

## 1. Test Results (Tests 1–14)

| # | Test | Outcome | Observed Evidence |
| --- | --- | --- | --- |
| 1 | Redis store unit test (`ping`, `sanitize_redis_url`) | **PASS** | `ping()` succeeded; `sanitize_redis_url` redacted `supersecretpass` (`sanitized_url_redacts_secret: true`) |
| 2 | Atomic sliding-window boundary (`20` concurrent threads, `limit=5/10`) | **PASS** | `allowed: 5`, `blocked: 15`, `pttl_ms_bounded: true` (`0 < PTTL <= 10000`) |
| 3 | Two independent Uvicorn workers sharing Redis (`8101`, `8102`) | **PASS** | Both started in `APP_ENV=production` against `redis://127.0.0.1:56379/0` |
| 4 | Combined request count respects limit (`3/10`) | **PASS** | Alternating requests `[w1, w2, w1, w2, w1]` yielded `[422, 422, 422, 429, 429]` (`combined_allowed: 3`) |
| 5 | Cross-instance `429` & `Retry-After` | **PASS** | Worker 2 returned `429` on 4th combined request (`w2_retry_after: "10"`) |
| 6 | Independent client identities (`203.0.113.10` vs `203.0.113.11`) | **PASS** | Client 1 `[422, 422, 429]`; Client 2 independent `422` |
| 7 | Spoofed `X-Forwarded-For` rejection (`TRUSTED_PROXIES=[]`) | **PASS** | Request with `X-Forwarded-For: 198.51.100.99` returned `429`; only `uniguide:rl:auth_login:127.0.0.1` existed in Redis |
| 8 | Trusted proxy forwarding (`TRUSTED_PROXIES=["127.0.0.1", "10.0.0.0/8"]`) | **PASS** | Multi-hop `X-Forwarded-For: 203.0.113.10, 10.0.0.5` resolved to `203.0.113.10` and enforced `2/10` |
| 9 | Production startup failure when Redis URL missing | **PASS** | `None` and `""` both raised `ValidationError` |
| 10 | Production startup failure when Redis unreachable | **PASS** | `create_app()` raised `RateLimitBackendError` without exposing `supersecretpass` |
| 11 | Production startup failure when Redis URL unsupported/malformed | **PASS** | `memory://local`, `http://127.0.0.1:6379`, and `redis://` all raised `ValidationError` |
| 12 | Runtime Redis outage fail-closed behavior | **PASS** | Terminating `redis-server.exe` caused Worker 1 (`8101`) to return `HTTP 503` (`RATE_LIMIT_BACKEND_UNAVAILABLE`, `Retry-After: 5`) |
| 13 | Runtime Redis recovery | **PASS** | Restarting `redis-server.exe` restored normal enforcement (`status_after_recovery: 422`) without restarting Uvicorn |
| 14 | Development/test in-memory behavior | **PASS** | `APP_ENV=development` without Redis URL enforced `1/10` (`422`, then `429`) |
