# Stage 8B — Concurrency & Race Condition Test (`STAGE_8B_CONCURRENCY_TEST.md`)

**Date:** 2026-12-02  
**Target Environment:** Isolated PostgreSQL 16.6 (`uniguide_stage8b_disposable`, 2 Uvicorn worker processes)

---

## 1. Hardening Implemented

- Added PostgreSQL row-level locking via `.with_for_update()` on `EntityRevision` in `backend/app/services/publication.py` (`transition_revision()`).
- Serializes concurrent state transitions on the same revision row at the database level while allowing independent entities to progress without lock contention.

---

## 2. Observed Concurrency Results

Executed simultaneous HTTP requests across 2 Uvicorn workers against `uniguide_stage8b_disposable`:

| Concurrency Scenario | Expected | Observed | Status |
| --- | --- | --- | --- |
| Simultaneous `approve` on same entity revision | One `200`, one `409` | `concurrent_approve_statuses: [200, 409]` | **PASS** |
| Simultaneous `publish` on same entity revision | One `200`, one `409` | `concurrent_publish_statuses: [200, 409]` | **PASS** |
| Simultaneous updates on different entities | Both `200` | `simultaneous_diff_entities_statuses: [200, 200]` | **PASS** |

---

## 3. Verdict

**PASS** — Row-level `.with_for_update()` locking prevents double-approval and double-publication race conditions (`[200, 409]`) without blocking parallel transitions on distinct entities (`[200, 200]`).
