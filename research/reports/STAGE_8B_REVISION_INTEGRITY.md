# Stage 8B — Entity Revision Integrity Audit (`STAGE_8B_REVISION_INTEGRITY.md`)

**Date:** 2026-12-02  
**Target Environment:** Isolated PostgreSQL 16.6 (`uniguide_stage8b_disposable`, synthetic test records only)

---

## 1. Hardening Implemented

Updated `backend/app/services/publication.py` and `backend/app/api/v1/admin_publication.py` to enforce strict revision state and staleness invariants:
1. **Stale Revision Protection:** In `transition_revision()`, added a `STALE_REVISION_CONFLICT` (`HTTP 409`) check preventing an older revision (`rev.submitted_at`) from overwriting a newer already-published revision (`EntityRevision.published_at > rev.submitted_at`).
2. **Dedicated Rejection Endpoint:** Added `POST /api/v1/admin/revisions/{revision_id}/reject` with a `rejected` transition guard returning `HTTP 409` if the revision is not in `submitted` state.
3. **Multi-Entity Revision Coverage:** Verified revision workflow support beyond institutions, including `program` revisions.

---

## 2. Observed Test Results

| Test Case | Expected | Observed | Status |
| --- | --- | --- | --- |
| Newer revision (`r2`) publish | `200 OK` | `r2_publish: 200` | **PASS** |
| Older/stale revision (`r1`) publish attempt after `r2` | `409 Conflict` (`STALE_REVISION_CONFLICT`) | `r1_stale_overwrite_status: 409`, `r1_stale_error_code: "STALE_REVISION_CONFLICT"` | **PASS** |
| Reject revision (`r3`) via `POST /api/v1/admin/revisions/{revision_id}/reject` | `200 OK` | `r3_reject_status: 200` | **PASS** |
| Publish rejected revision (`r3`) | `409 Conflict` | `r3_publish_rejected_status: 409` | **PASS** |
| Program entity revision publish | `200 OK`, state `published` | `program_revision_publish_status: 200`, `program_revision_state: "published"` | **PASS** |

---

## 3. Verdict

**PASS** — Stale revision overwrites are blocked with `STALE_REVISION_CONFLICT` (`409`), rejected revisions cannot be published (`409`), and non-institution entities (`program`) complete the revision lifecycle cleanly.
