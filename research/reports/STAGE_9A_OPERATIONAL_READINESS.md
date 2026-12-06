# Stage 9A — Operational Readiness Audit (`STAGE_9A_OPERATIONAL_READINESS.md`)

**Date:** 2026-12-02  
**Scope:** Application configuration (`backend/app/core/config.py`, `backend/app/main.py`, `backend/app/core/logging.py`, `backend/app/core/exceptions.py`, `backend/app/db/session.py`), PostgreSQL roles on `uniguide_test_6b`, and repository documentation.

---

## 1. Operational Controls Checklist

| Control | Status | Observed Evidence & Gaps |
| --- | --- | --- |
| **Admin Authentication & TOTP MFA** | **PASS** | `users.mfa_enabled`, `max_failed_logins: 5`, `lockout_minutes: 15`; end-to-end MFA login verified in Stage 8A/8B (`stage8a_e2e.py`) |
| **Two-Person Approval** | **PASS** | Enforced by PostgreSQL check constraints (`chk_rev_two_person_approval` and `PublicationWorkflowMixin`) and verified in Stage 8A/8B |
| **Audit Logs** | **PASS** | Append-only `audit_events` table with PostgreSQL `DELETE` trigger verified in Stage 8B (`audit_delete_blocked_by_trigger: true`) |
| **Database Backup & Restoration** | **PASS** | Backup & restore procedure verified in [STAGE_7_1_BACKUP_RECOVERY_AUDIT.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_7_1_BACKUP_RECOVERY_AUDIT.md); automated production schedule not yet deployed |
| **Structured Error & Request Logging** | **PASS** | `structlog` JSON logging (`logging.py`), `X-Request-ID` middleware (`main.py`), unified `AppError` JSON envelope (`exceptions.py`) |
| **Environment Configuration** | **PASS** | Pydantic `Settings` driven by `.env` (`backend/.env.example` present) |
| **Secret Management** | **FAIL** | `config.py` defines default `jwt_secret_key = "dev-only-override-via-env-min-32-chars"` with no startup guard rejecting the dev default when `app_env == "production"` |
| **CORS Configuration** | **FAIL** | `backend/app/main.py` does not configure `CORSMiddleware` or allowed origin policies |
| **API Rate Limiting** | **FAIL** | `backend/app/main.py` has no rate-limiting middleware on public or authentication endpoints |
| **Production Database Permissions** | **FAIL** | `pg_roles` on `uniguide_test_6b` has only `postgres` (`rolsuper: true`) and `uniguide_public_ro` (`rolcanlogin: false`); no dedicated non-superuser login role exists for the backend app |
| **Deployment & Rollback Documentation** | **FAIL** | No deployment runbook or production rollback guide exists in the repository |

---

## 2. Verdict

**CONDITIONAL / FAIL ON PRODUCTION HARDENING** — Core governance controls (MFA, two-person approval, immutable audit logs, structured logging, backup/restore verification) **PASS**, while 5 production-deployment gaps (**secret guard, CORS, rate limiting, non-superuser app DB role, and deployment/rollback runbook**) must be remediated before any public production launch.
