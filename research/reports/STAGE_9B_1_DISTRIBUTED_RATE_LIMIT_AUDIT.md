# Stage 9B.1 — Distributed Rate Limiter Verification Audit (`STAGE_9B_1_DISTRIBUTED_RATE_LIMIT_AUDIT.md`)

**Date:** 2026-12-03  
**Component Audited:** [rate_limit.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/rate_limit.py), [config.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/config.py)  
**Verdict:** **FAIL FOR MULTI-WORKER PRODUCTION** (Process-local in-memory only; no shared backend implemented yet)

---

## 1. Architecture & Storage Findings

- **Where counters are stored:** `InMemorySlidingWindowStore._hits` (`collections.defaultdict(deque)`) protected by `threading.Lock()` inside [rate_limit.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/rate_limit.py).
- **Counter scope:** **Process-local** (each Uvicorn/Gunicorn worker process maintains its own isolated in-memory dictionary).
- **Shared storage status:** `Settings.rate_limit_storage_url` exists as a configuration field in [config.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/config.py), but `register_rate_limiter()` does not connect to Redis or any external store and always instantiates `InMemorySlidingWindowStore()`.
- **Client identity key:** `f"{rule.bucket}:{request.client.host}"` (does not extract `X-Forwarded-For` behind a reverse proxy).

---

## 2. Test Results (Tests 1–10)

Executed against two independent Uvicorn workers (`127.0.0.1:8101` and `127.0.0.1:8102`) with identical configuration (`APP_ENV=production`, `RATE_LIMIT_AUTH_LOGIN=2/10`, `RATE_LIMIT_STORAGE_URL=redis://nonexistent-redis:6379/0`):

| # | Test | Outcome | Observed Evidence |
| --- | --- | --- | --- |
| 1 | Inspect `backend/app/core/rate_limit.py` | **PASS** | Inspected `InMemorySlidingWindowStore`, `classify_request_rule`, and `register_rate_limiter` |
| 2 | Identify where rate-limit counters are stored | **PASS** | Stored in `InMemorySlidingWindowStore._hits` in Python process heap |
| 3 | Determine whether counters are process-local or shared | **PASS** | Confirmed **process-local**; `rate_limit_storage_url` is not wired to any shared store |
| 4 | Start two independent Uvicorn workers with identical config | **PASS** | Both `127.0.0.1:8101` and `127.0.0.1:8102` started and served `/openapi.json` (`200`) |
| 5 | Send requests across both instances using same client identity | **PASS** | Sent 3 `POST /api/v1/auth/login` requests to Worker 1, then 3 to Worker 2 |
| 6 | Combined request count respects configured limit (`2/10`) | **FAIL** | Worker 1 allowed `2` (`[422, 422, 429]`) and Worker 2 **also** allowed `2` (`[422, 422, 429]`); **combined allowed requests = `4`** (2x the configured limit of `2`) |
| 7 | HTTP `429` and `Retry-After` behavior across instances | **FAIL** (cross-instance) / **PASS** (per-worker) | Each worker returned `429` with `Retry-After: 10` on its own 3rd request, but Worker 2 did not return `429` after Worker 1 exhausted the limit |
| 8 | Separate client identities have independent limits | **PASS** (in-store) / **CAVEAT** (HTTP proxy) | `InMemorySlidingWindowStore` isolated `10.0.0.1` (`[True, True, False]`) from `10.0.0.2` (`[True, True, False]`); however, HTTP middleware uses `request.client.host`, so reverse-proxied clients would share the proxy IP unless trusted `X-Forwarded-For` handling is added |
| 9 | Behavior when shared storage becomes unavailable | **NOT TESTED** | No shared storage backend (e.g., Redis) is implemented yet; `RATE_LIMIT_STORAGE_URL=redis://nonexistent-redis:6379/0` was ignored |
| 10 | Production config cannot silently fall back to process-local if shared storage is mandatory | **FAIL** | `APP_ENV=production` started cleanly and silently used process-local memory even with `RATE_LIMIT_STORAGE_URL=redis://nonexistent-redis:6379/0` |

---

## 3. Limitation & Production Recommendations

### Limitation
- In any multi-worker (`--workers N`) or multi-container deployment, an attacker or client receives `N × limit` requests before being throttled (`4` instead of `2` across `2` workers).

### Recommended Production-Safe Shared Backend (Not Yet Implemented)
1. **Redis Sliding-Window / Token-Bucket Store (`redis.asyncio`):** Implement a `RedisRateLimitStore` using atomic Lua script / `ZREMRANGEBYSCORE` + `ZCARD` + `ZADD` keyed by `RATE_LIMIT_STORAGE_URL`.
2. **Mandatory Production Guard:** Update `Settings.validate_production_security()` so `APP_ENV=production` rejects missing `RATE_LIMIT_STORAGE_URL` (unless explicitly opted into single-worker/edge-gateway mode) and fails fast on unreachable Redis rather than silently falling back to process-local memory.
3. **Trusted Proxy Client IP Extraction:** Parse `X-Forwarded-For` only from configured trusted proxy CIDRs so distinct users behind a load balancer do not share a single bucket.
