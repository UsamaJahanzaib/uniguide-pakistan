# Stage 9B — CORS Security (`STAGE_9B_CORS_SECURITY.md`)

**Date:** 2026-12-03  
**Files Modified:** [config.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/config.py), [main.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/main.py), [.env.example](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/.env.example)

---

## 1. Configuration Implemented

- Added `CORSMiddleware` in `create_app()` driven by environment-configured `Settings`:
  - `cors_allowed_origins` (default local dev: `["http://localhost:3000", "http://127.0.0.1:3000"]`; overridden via `CORS_ALLOWED_ORIGINS` in production).
  - `cors_allow_methods`: `["GET", "POST", "PUT", "PATCH", "OPTIONS"]` (excludes `DELETE`).
  - `cors_allow_headers`: `["Authorization", "Content-Type", "X-Request-ID"]`.
  - `allow_credentials=True` with explicit `ValidationError` guard forbidding `"*"` in `cors_allowed_origins` in all environments.

---

## 2. HTTP Verification Results

| Test Case | Expected | Observed | Status |
| --- | --- | --- | --- |
| Wildcard `"*"` in `cors_allowed_origins` | Rejected (`ValidationError`) | `wildcard_rejected: true` | **PASS** |
| Allowed origin `Origin: https://uniguide.pk` | `Access-Control-Allow-Origin: https://uniguide.pk`, `Allow-Credentials: true` | `allowed_origin_status: 200`, `allowed_origin_header: "https://uniguide.pk"`, `allowed_credentials: "true"` | **PASS** |
| Unauthorized origin `Origin: https://evil.example.com` | `Access-Control-Allow-Origin` omitted | `rejected_origin_status: 200`, `rejected_origin_header_absent: true` | **PASS** |
| Disallowed preflight `OPTIONS` (`DELETE`) | Rejected (`400`) | `preflight_delete_status: 400` | **PASS** |
