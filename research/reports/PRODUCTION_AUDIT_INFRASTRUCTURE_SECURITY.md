# Production Readiness Audit — Infrastructure & Security

**Audit Date:** 2026-12-06  
**Inspected Files:**
- [config.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/config.py)
- [main.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/main.py)
- [.env.example](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/.env.example)
- [env.ts](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/constants/env.ts)

---

## 1. Application Security Controls (Implemented)
- **Production Startup Guards (`Settings.validate_production_security` in `config.py`):**
  - Rejects wildcard `'*'` in `cors_allowed_origins`.
  - When `APP_ENV=production`:
    - **Forbids** `ENABLE_PREVIEW_MODE=true` or non-empty `PREVIEW_DATABASE_URL`.
    - **Rejects** missing, `< 32` char, or known insecure `JWT_SECRET_KEY` values (`INSECURE_JWT_SECRETS`).
    - **Requires** `RATE_LIMIT_STORAGE_URL` (`redis://` or `rediss://`) when `rate_limit_enabled=True`.
- **Frontend Production Guards (`resolveEnv` in `env.ts`):**
  - In production (`VITE_APP_ENV=production` or `PROD=true`), throws on missing `VITE_API_BASE_URL`, `localhost` API URLs, `VITE_USE_SYNTHETIC_DEV_DATA=true`, or `VITE_ENABLE_PREVIEW_MODE=true`.
- **API Hardening (`main.py`):**
  - OpenAPI/Swagger (`/docs`, `/redoc`, `/openapi.json`) disabled automatically in `production`.
  - `enforce_max_request_size` (`1,048,576` bytes limit -> HTTP `413`).
  - `attach_request_id` (`X-Request-ID`).
  - Least-privilege DB role separation documented in `.env.example` (`uniguide_app`, `uniguide_public_ro`, `postgres` for migrations only).
  - Secret redaction (`sanitize_redis_url`) for logs.

---

## 2. Infrastructure & Deployment Gaps (Not Yet Implemented)
Inspection of the repository root, `backend/`, and `frontend/` confirms the following **missing** production artifacts:
1. **No Containerization:** No `Dockerfile` or `docker-compose.yml` exists for backend, frontend, PostgreSQL, or Redis.
2. **No CI/CD Pipeline:** No `.github/workflows/` or automated build/test/deploy pipeline exists.
3. **No Hosting / Reverse Proxy / TLS Config:** No Nginx/Caddy/Traefik config, domain/DNS setup, HTTPS termination, or CDN/static build hosting config exists.
4. **Local Portable Runtime Only:** Current runtime relies on local Windows portable PostgreSQL (`127.0.0.1:55432`), local portable Redis (`127.0.0.1:6379`), local `uvicorn`, and local Vite dev server.
5. **No Operational Observability / Backup Automation:** No automated production backup schedule, log aggregation, uptime alerting, or error tracking (e.g., Sentry) configuration is present in the repo.
