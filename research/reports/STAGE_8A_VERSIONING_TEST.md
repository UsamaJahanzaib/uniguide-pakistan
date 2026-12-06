# Stage 8A — Scenario 5: Published Record Update & Versioning Test

- **Endpoints Tested:** `POST /api/v1/admin/revisions/institution/{id}`, `POST /api/v1/admin/revisions/{rev_id}/approve`, `POST /api/v1/admin/revisions/{rev_id}/publish` (backed by Alembic `0004_stage8a_entity_revisions` `entity_revisions` table)
- **Observed Results:**
  - Researcher submits revision (`city: "Islamabad" → "Lahore"`) → HTTP `201 Created`.
  - While under review, `GET /api/v1/public/universities/{slug}` still returned `city = "Islamabad"`.
  - Researcher self-approve revision → HTTP `403 FORBIDDEN`.
  - Reviewer approves revision → HTTP `200 OK`; Reviewer publishes revision → HTTP `200 OK`.
  - `GET /api/v1/public/universities/{slug}` now returns `city = "Lahore"`, with prior value `"Islamabad"` preserved in `change_log` and all transitions in `audit_events`.
  - *(Note: Initial run caught a FastAPI route-order collision between `/revisions/{entity_type}/{entity_id}` and `/revisions/{revision_id}/approve`; fixed route order in `admin_publication.py` and re-verified `PASS`.)*
- **Verdict:** **PASS**
