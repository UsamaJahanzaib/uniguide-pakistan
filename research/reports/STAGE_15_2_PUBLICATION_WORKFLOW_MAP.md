# Stage 15.2 — Publication Workflow Map (`STAGE_15_2_PUBLICATION_WORKFLOW_MAP.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.2 — Two-Person Publication & Revision Workflow Specification  
**Date:** 2026-12-05  

---

## 1. Entity Lifecycle Transitions (`admin_publication.py` + `PublicationService`)

Supported `entity_type` values (`PUBLISHABLE_MODELS`): `institution`, `campus`, `affiliation`, `program`, `program_offering`, `eligibility_rule`, `admission_cycle`, `fee_schedule`, `scholarship`, `program_accreditation`, `qualification`.

| Transition | Endpoint | Required Role | Auth & Preconditions | DB Changes | Audit Events & Change Log | Failure Responses |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `draft` -> `submitted` | `POST /api/v1/admin/workflow/{entity_type}/{entity_id}/submit` | `researcher`, `reviewer`, `admin` | Active JWT (`get_current_user`); current state `draft` | `publication_state='submitted'`, `submitted_by=actor.user_id`, `submitted_at=now` | `audit_events(SUBMIT)`, `change_log(publication_state)` | `401` unauth/inactive, `403` role, `404` missing, `409` invalid state |
| `submitted` -> `approved` | `POST /api/v1/admin/workflow/{entity_type}/{entity_id}/approve` | `reviewer`, `admin` | Active JWT; current state `submitted`; **`entity.submitted_by != actor.user_id`** | `publication_state='approved'`, `approved_by=actor.user_id`, `approved_at=now` | `audit_events(APPROVE)`, `change_log(publication_state)` | `403 TWO_PERSON_VIOLATION` if self-approval, `403` role, `409` invalid state |
| `approved` -> `published` | `POST /api/v1/admin/workflow/{entity_type}/{entity_id}/publish` | `reviewer`, `admin` | Active JWT; current state `approved`; `approved_by` & `approved_at` non-null; **`entity.submitted_by != actor.user_id`** | `publication_state='published'`, `published_at=now` | `audit_events(PUBLISH)`, `change_log(publication_state)` | `403 TWO_PERSON_VIOLATION`, `409 MISSING_APPROVAL_METADATA` / invalid state |
| `submitted` -> `rejected` | `POST /api/v1/admin/workflow/{entity_type}/{entity_id}/reject` | `reviewer`, `admin` | Active JWT; current state `submitted` | `publication_state='rejected'` (can return to `draft` or `archived`) | `audit_events(REJECT)`, `change_log(publication_state)` | `401`, `403` role, `404`, `409` |
| `draft`/`submitted`/`approved`/`published`/`rejected` -> `archived` | `POST /api/v1/admin/workflow/{entity_type}/{entity_id}/archive` | `reviewer`, `admin` | Active JWT | `publication_state='archived'` (terminal) | `audit_events(ARCHIVE)`, `change_log(publication_state)` | `401`, `403`, `404`, `409` |

---

## 2. Post-Publication Revisions (`entity_revisions`)

1. **Create Revision:** `POST /api/v1/admin/revisions/{entity_type}/{entity_id}` (`researcher`, `reviewer`, `admin`). Requires target entity `publication_state == 'published'` (`404 NOT_FOUND_OR_NOT_PUBLISHED` otherwise). Inserts `entity_revisions` (`revision_state='submitted'`, `submitted_by=actor.user_id`) and logs `audit_events(SUBMIT)`.
2. **Approve Revision:** `POST /api/v1/admin/revisions/{revision_id}/approve` (`reviewer`, `admin`). Locks row with **`SELECT ... FOR UPDATE`** (`with_for_update()`), enforces `rev.submitted_by != actor.user_id` (`403 TWO_PERSON_VIOLATION`), sets `revision_state='approved'`, `approved_by`, `approved_at`, logs `APPROVE`.
3. **Publish Revision:** `POST /api/v1/admin/revisions/{revision_id}/publish` (`reviewer`, `admin`). Locks row with `with_for_update()`, enforces two-person check, and checks for newer published revisions (`published_at > rev.submitted_at` -> **`409 STALE_REVISION_CONFLICT`** concurrency guard). Applies `proposed_changes` to target entity with per-field `change_log` entries and `audit_events(PUBLISH)`.
4. **Reject Revision:** `POST /api/v1/admin/revisions/{revision_id}/reject` (`reviewer`, `admin`). Locks row with `with_for_update()`, sets `revision_state='rejected'`, logs `REJECT`.

---

## 3. Institution vs. Child-Record Publication Independence

Approving or publishing an `institution` does **not** automatically publish its child records:
- Every child table (`campuses`, `programs`, `program_offerings`, `program_accreditations`, `admission_cycles`, `eligibility_rules`, `fee_schedules`, `scholarships`) has its own independent `publication_state` column and must be individually transitioned (`draft` -> `submitted` -> `approved` -> `published`).
- All 12 `published_*` views enforce **both** parent view membership (e.g., `JOIN published_institutions` / `JOIN published_programs`) **and** `child.publication_state = 'published'` (plus verification/recognition/date gates).
