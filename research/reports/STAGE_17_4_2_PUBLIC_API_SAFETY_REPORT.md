# Stage 17.4.2 — Public API Safety Report

**Date:** 2026-12-05  
**Live Backend Inspected:** `http://127.0.0.1:8000` (FastAPI dev daemon)

---

## 1. Live Configuration & Endpoint Verification
- **Public Database (`DATABASE_URL`):** `postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_test_6b`
- **Preview Database (`PREVIEW_DATABASE_URL`):** `postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_preview_dev` (`ENABLE_PREVIEW_MODE=true`, `APP_ENV=development`)
- **Live Public Endpoint Check:** `GET http://127.0.0.1:8000/api/v1/public/universities` -> HTTP `200` `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` (**0 synthetic institutions, 0 draft records leaked**).
- **Live Preview Endpoint Check:** `GET http://127.0.0.1:8000/api/v1/preview/universities?page_size=1` -> HTTP `200` returning isolated `uniguide_preview_dev` draft records (`Abasyn University`, etc.).
- **Production Safety:** `Settings` and `create_app()` reject `ENABLE_PREVIEW_MODE=true` and `PREVIEW_DATABASE_URL` when `APP_ENV="production"`.
