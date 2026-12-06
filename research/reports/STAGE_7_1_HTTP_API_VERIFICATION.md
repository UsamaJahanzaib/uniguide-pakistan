# Stage 7.1 — Audit 5: API Verification (SQL Role vs. Live HTTP)

## A. SQL Under `SET LOCAL ROLE uniguide_public_ro`
- Verified directly against `uniguide_test_6b` in Audit 4 (`10/10` privilege blocks passed, `published_*` views return `0` draft rows). — **PASS**

## B. Live HTTP Requests Through Running FastAPI/Uvicorn (`127.0.0.1:8017` against committed `draft` `uniguide_test_6b`)
- `GET /api/v1/health` → `200 {"status": "ok", "database": "connected"}` — **PASS**
- `GET /api/v1/public/universities` → `200 {"items": [], "total": 0, ...}` (no draft leak) — **PASS**
- `GET /api/v1/public/universities/quaid-i-azam-university` → `404 NOT_FOUND` (no draft leak) — **PASS**
- `GET /api/v1/public/programs` → `200 {"items": [], "total": 0}` — **PASS**
- `GET /api/v1/public/admissions?scope=current` → `200 {"items": [], "total": 0}` — **PASS**
- `GET /api/v1/public/fees?scope=current` → `200 {"items": [], "total": 0}` — **PASS**
- `GET /api/v1/public/scholarships` → `200 {"items": [], "total": 0}` — **PASS**
- `GET /api/v1/public/accreditations` → `200 {"items": [], "total": 0}` — **PASS**
- `GET /api/v1/admin/jobs` (unauthenticated) → `401 UNAUTHORIZED` — **PASS**

## Scope Distinction (Honest Reporting)
- **Live HTTP verification of non-empty published payloads** (comparison caveats, provenance, unknown scholarship responses on real imported rows over live Uvicorn HTTP) is **`NOT TESTED`** against the committed `draft` database because Stage 7.1 strictly forbids publishing any imported records. Those populated behaviors were verified in Stage 6C/6D.2 `pytest` and Stage 7 rolled-back `TestClient` smoke tests.

**Audit 5 Status:** **PASS WITH CONDITIONS** (`draft`-exclusion & auth HTTP checks **PASS**; live HTTP on published real records **NOT TESTED** until controlled publication).
