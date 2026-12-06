# Stage 9B.2 — Redis Distributed Rate Limiting Implementation (`STAGE_9B_2_REDIS_RATE_LIMIT_IMPLEMENTATION.md`)

**Date:** 2026-12-03  
**Files Modified:** [rate_limit.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/rate_limit.py), [config.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/config.py), [requirements.txt](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/requirements.txt), [.env.example](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/.env.example)

---

## 1. Redis Sliding-Window Store (`RedisRateLimitStore`)

- **Dependency:** Added `redis>=5.0` (`redis-8.2.0` installed and verified).
- **Atomic Lua Enforcement:** `RedisRateLimitStore` executes a single atomic Lua script per request:
  1. Uses Redis server `TIME` (`now_ms`) so multi-worker clocks never drift.
  2. Evicts expired entries via `ZREMRANGEBYSCORE key -inf cutoff`.
  3. Checks `ZCARD key >= max_requests`; if exceeded, computes `Retry-After` (`>= 1`s) from the oldest sorted-set score, refreshes `PEXPIRE key window_ms`, and returns `{0, 0, retry_after}`.
  4. Otherwise adds unique member `"{time_ns}:{uuid4().hex}"` at score `now_ms`, refreshes `PEXPIRE key window_ms` (preventing unbounded Redis memory growth), and returns `{1, remaining, 0}`.
- **Key Strategy:** `"{RATE_LIMIT_KEY_PREFIX}:{bucket}:{client_ip}"` (default prefix `uniguide:rl`).

---

## 2. Production Startup Validation & Credential Safety

- `Settings.validate_production_security()` in [config.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/config.py):
  - Rejects missing/empty `RATE_LIMIT_STORAGE_URL` when `APP_ENV=production` and `RATE_LIMIT_ENABLED=true`.
  - Rejects unsupported or malformed schemes (`memory://`, `http://`, missing hostname) in all environments.
- `create_rate_limit_store()` calls `store.ping()` during `create_app()` startup and raises `RateLimitBackendError` if Redis is unreachable — **never** falling back to process-local memory in production.
- `sanitize_redis_url()` strips username/password (`redis://***@host:port/db`) before logging or raising errors.

---

## 3. Trusted Proxy & Failure Behavior

- **Trusted Proxy Resolution (`resolve_client_ip`):**
  - Ignores `X-Forwarded-For` unless `request.client.host` is inside `TRUSTED_PROXIES` (parsed IP/CIDR list).
  - Walks `X-Forwarded-For` right-to-left skipping trusted proxy hops to extract the real client IP.
  - **Deployment Requirement:** Multi-worker Uvicorn behind a reverse proxy MUST be launched with `--no-proxy-headers` (so FastAPI's `TRUSTED_PROXIES` is authoritative) or `--forwarded-allow-ips` strictly matching `TRUSTED_PROXIES`, because Uvicorn's default `--forwarded-allow-ips="127.0.0.1"` otherwise rewrites `request.client.host` before FastAPI middleware runs.
- **Fail-Closed Outage Handling:**
  - If `RedisRateLimitStore.check_and_record()` raises `RateLimitBackendError` (`RedisError` / `OSError` / timeout), middleware returns `HTTP 503` (`RATE_LIMIT_BACKEND_UNAVAILABLE`, `Retry-After: 5`) and resumes normal enforcement automatically when Redis recovers.
- **Production Redis Expectations:**
  - Provision dedicated Redis (`>= 5.0` / `7.x`) with `maxmemory-policy volatile-ttl` or `allkeys-lru` and health-checked connectivity (`PING`).
