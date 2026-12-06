# Stage 8A — Scenario 2: Two-Person Approval Test

- **Endpoints Tested:** `POST /api/v1/admin/workflow/institution/{id}/approve`
- **Observed Results:**
  - Researcher self-approval attempt → HTTP `403 FORBIDDEN`.
  - Reviewer (separate user with TOTP MFA) approval → HTTP `200 OK`, `publication_state = "approved"`, `approved_by = cd5b683d-811e-4e07-8067-05a18fb0aa09`, `approved_at` recorded, `APPROVE` audit event logged.
- **Verdict:** **PASS**
