# Stage 18 — Publication Operation Requirements

**Date:** 2026-12-06  
**Inspected Backend:** [admin_publication.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/api/v1/admin_publication.py), [publication.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/publication.py)  
**Inspected Frontend:** [router.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/routes/router.tsx)

---

## 1. Existing Backend Capabilities (Already Implemented)
- **State Machine:** `draft -> submitted -> approved -> published` (plus `rejected`, `archived`).
- **Database Check Constraints:**
  - `chk_inst_two_person_approval`: `submitted_by IS NULL OR approved_by IS NULL OR submitted_by <> approved_by`.
  - `chk_inst_approval_metadata`: `approved` / `published` requires `approved_by IS NOT NULL AND approved_at IS NOT NULL`.
- **RBAC Endpoints:** `/api/v1/admin/workflow/{entity_type}/{entity_id}/submit|approve|publish|reject|archive`, `GET /admin/jobs`, `POST /admin/institutions`.
- **Audit Trail:** `AuditRepository.log_change` (`68` existing `audit_events`).

---

## 2. Missing Operational Requirements for National Publication

| Requirement | Current State | What Must Be Built / Provisioned |
|---|---|---|
| **Active Authorized Users & Admin Roles** | `14` users (`7` researcher, `7` reviewer) all `is_active = false`; `0` `admin` users | Provision & activate distinct `researcher`, `reviewer`, and `admin` accounts with MFA/strong passwords. |
| **Admin / Reviewer Web UI (`/admin`)** | **Missing** (`0` `/admin` routes in `router.tsx`) | Build authenticated `/admin` login, institution/campus/program/eligibility review queues, evidence viewer, and transition controls (`submit`, `approve`, `reject`, `publish`). |
| **Bulk / Batch Review Queue** | Single-entity workflow endpoints only | Add institution-level batch review & validation checks (prevent publishing an institution if child campuses/offerings are unverified/unresolved without explicit override). |
| **Stage 17.3.1 / 17.6 Correction Approval Flow** | Pending JSON/Markdown manifests only | Build review UI/CLI to inspect and apply human-approved `structured_criteria` updates and graduate/undergraduate rule scoping. |
| **Publication Readiness Gate Dashboard** | Not implemented | Track per-institution readiness (`0–285`) across all 8 coverage categories before a single Full National Launch switchover. |
