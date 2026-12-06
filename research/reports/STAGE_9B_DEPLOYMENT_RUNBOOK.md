# Stage 9B — Production Deployment & Rollback Runbook (`STAGE_9B_DEPLOYMENT_RUNBOOK.md`)

**Date:** 2026-12-03  
**Applies To:** UniGuide Pakistan Backend API (`backend/`) & PostgreSQL 16.6

---

## 1. Environment & Secret Provisioning

1. Copy [backend/.env.example](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/.env.example) as the template; never commit `.env` or real credentials.
2. Set `APP_ENV=production` and `LOG_LEVEL=INFO`.
3. Provision `JWT_SECRET_KEY` from a secret manager (minimum `32` random bytes, e.g., `openssl rand -hex 32`). Startup fails automatically if missing, default, or `< 32` chars.
4. Set explicit `CORS_ALLOWED_ORIGINS` (e.g., `["https://uniguide.pk"]`); `"*"` is rejected at startup.
5. Configure `RATE_LIMIT_STORAGE_URL` (e.g., Redis) for multi-worker Uvicorn/Gunicorn deployments so rate-limit state is shared across all workers.

---

## 2. PostgreSQL Provisioning, Roles & Migrations

1. Provision PostgreSQL 16.6 with `pg_trgm` support and dedicated database (e.g., `uniguide_prod`).
2. Run migrations **strictly** using the privileged `MIGRATION_DATABASE_URL` (never `uniguide_app`):
   ```bash
   DATABASE_URL="$MIGRATION_DATABASE_URL" alembic upgrade head
   ```
3. Set a strong password for the least-privilege runtime role created by `0005_stage9b_app_role`:
   ```sql
   ALTER ROLE uniguide_app WITH PASSWORD '<secret-manager-password>';
   ```
4. Configure runtime `DATABASE_URL` to use `uniguide_app` (never `postgres` superuser).
5. Verify `uniguide_public_ro` remains `NOLOGIN` and `uniguide_app` can execute `SET LOCAL ROLE uniguide_public_ro`.

---

## 3. Application Startup, Health Checks & Logging

1. Start ASGI workers:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
   ```
2. Verify health check returns `HTTP 200`: `GET /api/v1/health` (exempt from rate limiting).
3. Collect `stdout` structured JSON logs (`structlog` with UTC ISO timestamps and `X-Request-ID` correlation).

---

## 4. Backup Scheduling & Restoration

1. **Pre-Migration & Daily Scheduled Backups:**
   ```bash
   pg_dump -h <host> -p <port> -U postgres -Fc -f uniguide_prod_$(date +%Y%m%d_%H%M%S).dump uniguide_prod
   ```
2. **Pre-Stage 9B Verified Local Backup:** `uniguide_test_6b_pre_stage9b.sql` (`11,737,935` bytes).
3. **Restoration Verification (always test on a scratch DB first):**
   ```bash
   createdb -h <host> -p <port> -U postgres uniguide_restore_verify
   pg_restore -h <host> -p <port> -U postgres -d uniguide_restore_verify <backup.dump>
   ```
   Verify row counts and `alembic_version` before switching traffic.

---

## 5. Rollback & Recovery (Application vs Schema)

- **Application Rollback (Preferred / Non-Destructive):**
  - Redeploy the previous application container/tag and restart workers.
  - Because additive migrations (`0001`–`0005`) preserve backward-compatible columns/views, rolling back application code does **not** require downgrading the database schema.
- **Database Schema Rollback (High Risk — Never Auto-Downgrade):**
  - **CRITICAL RULE:** Never automatically run `alembic downgrade` in production when a migration drops columns/tables or could lose data.
  - Only downgrade if the migration is verified lossless on a staging snapshot; otherwise, **restore from the pre-migration `pg_dump` backup** into a fresh database and cut over.

---

## 6. Security Incident Response

1. Rotate `JWT_SECRET_KEY` and `uniguide_app` password immediately; restart API workers.
2. Revoke active refresh tokens (`UPDATE refresh_tokens SET revoked_at = NOW() WHERE revoked_at IS NULL`).
3. Inspect append-only `audit_events` and structured JSON logs by `X-Request-ID` / `actor_user_id`.
4. If unauthorized publication occurred, transition affected `entity_revisions` / entities back via administrative workflow or restore from verified backup.
