# Stage 8A — Scenario 7: Live HTTP API Verification

All scenarios were executed over real HTTP against a running Uvicorn FastAPI server (`127.0.0.1:8018`) connected to `uniguide_test_6b` (`PostgreSQL 16.6`), with `POST /api/v1/auth/login`, `POST /api/v1/admin/institutions`, `POST /api/v1/admin/workflow/...`, `POST /api/v1/admin/revisions/...`, and `GET /api/v1/public/universities` / `/universities/{slug}` verified end-to-end.

**Verdict:** **PASS**
