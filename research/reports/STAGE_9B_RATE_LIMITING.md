# Stage 9B — API Rate Limiting (`STAGE_9B_RATE_LIMITING.md`)

**Date:** 2026-12-03  
**Files Added/Modified:** [rate_limit.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/rate_limit.py), [config.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/config.py), [main.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/main.py)

---

## 1. Implementation Summary

- Added configurable sliding-window rate-limiting middleware (`register_rate_limiter`) with per-bucket limits (`<max_requests>/<window_seconds>`):
  - `auth_login` (`/api/v1/auth/login`): default `10/60`
  - `auth_mfa` (`/api/v1/auth/mfa/verify`): default `10/60`
  - `auth_refresh` (`/api/v1/auth/refresh`): default `20/60`
  - `public_read` (`/api/v1/public/*`): default `120/60`
  - `public_compare` (`/api/v1/public/compare`): default `30/60`
  - `admin_write` (`/api/v1/admin/*`): default `60/60`
  - `/api/v1/health`: exempt so readiness/liveness probes never fail with `429`.
- Returns `HTTP 429` JSON `RATE_LIMIT_EXCEEDED` with `Retry-After` (`>= 1`s), `X-RateLimit-Limit`, and `X-RateLimit-Remaining`.
- Sliding-window eviction automatically restores access once the window expires (no permanent user lockout).

---

## 2. HTTP Verification Results

| Endpoint Bucket | First 2 Requests Not `429` | 3rd Request `429` | `Retry-After >= 1` | Status |
| --- | --- | --- | --- | --- |
| `/api/v1/health` (exempt) | `4/4` returned `200` | N/A | N/A | **PASS** |
| `auth_login` | `true` | `true` | `true` | **PASS** |
| `auth_mfa` | `true` | `true` | `true` | **PASS** |
| `auth_refresh` | `true` | `true` | `true` | **PASS** |
| `public_compare` | `true` | `true` | `true` | **PASS** |
| `public_read` | `true` | `true` | `true` | **PASS** |
| `admin_write` | `true` | `true` | `true` | **PASS** |
| Window expiry recovery (`1/1`s + `1.15`s sleep) | `true` | `true` | Recovered (`!= 429`) | **PASS** |

---

## 3. Multi-Worker Production Storage Requirement

- `InMemorySlidingWindowStore` is suitable for single-process development or single-worker testing.
- **Production Multi-Worker Requirement:** Multi-worker Uvicorn/Gunicorn deployments MUST provision a shared Redis backend via `RATE_LIMIT_STORAGE_URL` (or enforce equivalent shared edge/API-gateway rate limiting in Nginx/Cloudflare/ALB) so request counters are synchronized across all worker processes.
