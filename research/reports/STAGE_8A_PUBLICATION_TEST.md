# Stage 8A — Scenario 3: Publication Test

- **Endpoints Tested:** `POST /api/v1/admin/workflow/institution/{id}/publish`, `GET /api/v1/public/universities`, `GET /api/v1/public/universities/{slug}`
- **Observed Results:**
  - Reviewer publishes approved synthetic record → HTTP `200 OK`, `publication_state = "published"`.
  - `GET /api/v1/public/universities` → `total = 1` (only the synthetic record; all `285` real `draft` institutions remained invisible).
  - `GET /api/v1/public/universities/{slug}` → `200 OK` with `provenance.source_url = "https://hec.gov.pk/stage8a-syn"` and `caveats = ["CLASSIFICATION_PENDING"]`.
- **Verdict:** **PASS**
