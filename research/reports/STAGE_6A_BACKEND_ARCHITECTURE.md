# Stage 6A — Production Backend Architecture

## 1. Technology Stack & Layering
- **API Framework:** **FastAPI** (async ASGI via Uvicorn/Gunicorn) with **Pydantic v2** strict request/response schemas.
- **Database & ORM:** **PostgreSQL 16+** with **SQLAlchemy 2.0** (async `psycopg` driver) and **Alembic** for versioned schema migrations (including `published_*` views).
- **Auth:** **Short-lived JWT Access Tokens (15 min) + HttpOnly Secure Refresh Session Cookies (7 days)** backed by a revocable `user_sessions` table in PostgreSQL.
  - *Security Rationale:* Pure stateless JWTs cannot be revoked immediately upon role downgrade or compromise; pairing short-lived JWTs with DB-backed refresh tokens gives stateless read speed on public/admin requests plus instant revocation and auditability.
- **Background Jobs:** **ARQ / Celery + Redis** (or APScheduler + PostgreSQL job queue for low-volume MVP) for scheduled regulator/university freshness checks, link-rot monitoring, and stale-admission auto-flagging. Never auto-publish scraped updates without reviewer approval.
- **Rate Limiting & Caching:** Redis-backed sliding-window rate limiting (`slowapi` / middleware: 60 req/min public IP, 300 req/min authenticated, 10 req/min auth endpoints).
- **Logging & Observability:** Structured JSON logging (`structlog`) with `request_id`, `user_id`, `role`, latency, and DB query metrics; separate immutable `change_log` & `audit_events` tables in PostgreSQL.

## 2. Strict Separation of Concerns

```text
+-------------------------------------------------------------------------+
| 1. Public Student-Facing API (/api/v1/public/*)                         |
|    - Read-only; queries ONLY published_* SQL views                      |
|    - Cannot access draft, suspended, fake, or unapproved tables         |
+-------------------------------------------------------------------------+
| 2. Administrative & Verification API (/api/v1/admin/*)                  |
|    - RBAC-protected (researcher, reviewer, admin)                       |
|    - Writes to staging/draft state; reviewer approval promotes to live  |
|    - Every mutation emits change_log + audit_events                     |
+-------------------------------------------------------------------------+
| 3. Research & Ingestion Workers (CLI / Scheduled Jobs)                  |
|    - Reads external HEC / council / university sources                  |
|    - Writes to staging/pending_review queue via ON CONFLICT DO UPDATE   |
|      + change_log (NEVER auto-publishes without reviewer sign-off)      |
+-------------------------------------------------------------------------+
```

## 3. Error Handling & Backup / Recovery
- **Unified Error Envelope:** `{ "error": { "code": "...", "message": "...", "request_id": "...", "details": [...] } }` — never leak SQL tracebacks or internal stack frames in production.
- **Backup & Recovery:** Automated daily `pg_dump` (encrypted, off-host) + continuous WAL archiving (PITR), tested monthly via restore into an isolated staging DB (`RPO <= 1 hour`, `RTO <= 4 hours`).
