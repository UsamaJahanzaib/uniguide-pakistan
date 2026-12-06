# Stage 8A — Scenario 1: Submission Test

- **Endpoint Tested:** `POST /api/v1/admin/institutions` (Live Uvicorn `127.0.0.1:8018` against `uniguide_test_6b`)
- **Actor:** Authenticated synthetic `researcher` (`stage8a-res-*@uniguide.pk`)
- **Observed Results:**
  - HTTP `201 Created`, `publication_state = "submitted"`, `submitted_by` recorded.
  - `change_log` and `audit_events` (`SUBMIT`) recorded atomically.
  - `GET /api/v1/public/universities/{slug}` → `404 NOT_FOUND`; `GET /api/v1/public/universities` → `total = 0` (zero public visibility).
- **Verdict:** **PASS**
