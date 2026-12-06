# Stage 8A — Scenario 4: Rejection Test

- **Endpoints Tested:** `POST /api/v1/admin/institutions` (submitted by reviewer), `POST /api/v1/admin/workflow/institution/{id}/approve` (self-approve check), `POST /api/v1/admin/workflow/institution/{id}/reject`
- **Observed Results:**
  - Creation → HTTP `201 Created` (`submitted`).
  - Reviewer self-approve attempt → HTTP `403 TWO_PERSON_VIOLATION`.
  - Rejection with reason `"Insufficient official charter evidence"` → HTTP `200 OK`, `publication_state = "rejected"`, `REJECT` audit event + `change_log` recorded.
  - `GET /api/v1/public/universities/{slug}` → `404 NOT_FOUND`.
- **Verdict:** **PASS**
