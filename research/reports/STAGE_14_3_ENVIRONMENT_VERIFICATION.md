# Stage 14.3 — Environment Verification

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Status:** **VERIFIED**

---

## 1. Runtime & Project Environment Inventory

| Component | Location / Version | Status |
| :--- | :--- | :--- |
| Backend Python Virtualenv | `scratch/.venv/Scripts/python.exe` (`Python 3.12.10`) | Verified (no global installs performed) |
| FastAPI / Uvicorn / Alembic / Pytest | `fastapi 0.165.0`, `uvicorn 0.55.0`, `alembic 1.20.1`, `pytest 9.2.0` | Verified inside `.venv` |
| PostgreSQL | Portable `PostgreSQL 16.6` (`scratch/pgsql_portable`, data dir `scratch/pgdata_stage5b`, port `55432`) | Started cleanly (using host EdgeWebView `msvcp140.dll` on `PATH` for `icuuc67.dll`) |
| Redis | Portable `Redis 5.0.14.1` (`scratch/redis_portable`, port `6379`) | Started cleanly |
| Backend Config | `APP_ENV=development`, `DATABASE_URL=postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_test_6b`, `RATE_LIMIT_STORAGE_URL=redis://127.0.0.1:6379/0` | Verified (`uniguide_app` role, non-superuser) |
| Frontend Dev Config | `frontend/src/constants/env.ts` (`http://127.0.0.1:8000/api/v1`) | Verified (no `.env` / `.env.local` overrides) |
