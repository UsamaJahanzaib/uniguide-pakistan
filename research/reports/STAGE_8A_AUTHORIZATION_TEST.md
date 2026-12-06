# Stage 8A — Scenario 6: Authorization & Negative Tests

- Unauthenticated `POST /api/v1/admin/institutions` → HTTP `401 UNAUTHORIZED` (**PASS**)
- Researcher `POST .../approve` → HTTP `403 FORBIDDEN` (**PASS**)
- Reviewer self-approval on own submission → HTTP `403 TWO_PERSON_VIOLATION` (**PASS**)
- Empty rejection reason (`reason: ""`) → HTTP `422 Unprocessable Entity` (**PASS**)
- Publish rejected/unapproved record → HTTP `409 INVALID_TRANSITION` (**PASS**)
- Direct `INSERT`/`UPDATE`/`DELETE`/`DROP VIEW` on `published_institutions` as `uniguide_public_ro` → `InsufficientPrivilege` (verified in Stage 7.1 Audit 4) (**PASS**)

**Verdict:** **PASS**
