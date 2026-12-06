# Production Readiness Audit — Publication Blockers

**Audit Date:** 2026-12-06  
**Key Question:** *Why are all 285 institutions still in `draft` (`0` published)?*

---

## 1. Governance & Workflow Design (`backend/app/services/publication.py`)
The platform intentionally enforces a strict **four-state publication gate**:
- `draft -> submitted -> approved -> published` (`ALLOWED_TRANSITIONS`).
- **Two-Person Rule:** `PublicationService.transition()` raises `403 TWO_PERSON_VIOLATION` if `entity.submitted_by == actor.user_id` on approval.
- **Mandatory Approval Gate:** Publishing requires `approved_by` and `approved_at` to be populated and `publication_state == "approved"`.
- **Public Read Isolation:** Public endpoints (`/api/v1/public/*`) query `published_*` views via `uniguide_public_ro`, which strictly filter for published records.

---

## 2. Exact Blockers Keeping All 285 Institutions in `draft`

### Blocker 1 — Zero Active Users & Zero Admin Accounts in Database
- `users` table contains `14` rows (`7` `researcher`, `7` `reviewer`), **all with `is_active = false`**.
- There are **`0` `admin` users** and **`0` active accounts** capable of logging in to `/api/v1/auth/login` and calling `/api/v1/admin/workflow/*`.

### Blocker 2 — No Frontend Admin / Reviewer UI
- `frontend/src/routes/router.tsx` has **no `/admin` routes** for login, draft inspection, submit/approve/publish transitions, or Stage 17.3.1/17.6 correction review.
- Although `backend/app/api/v1/admin_publication.py` exposes workflow endpoints, human reviewers have no web interface to review and approve records.

### Blocker 3 — Unresolved Data Quality & Verification Flags
Even if active reviewers existed, large portions of the dataset are not ready for unreviewed bulk publication:
- `18` institutions are flagged `verification_status = 'needs_review'`.
- `59` institutions are `classification_pending`.
- `5` institutions are `operational_status = 'suspended'`.
- `280 / 500` campuses (`56.0%`) have `hec_recognition_status = 'unverified'`, plus `25` `restricted` and `19` `suspended`.
- `20` offerings remain `unresolved_campus`.
- All `182` `eligibility_rules` have `'null'::jsonb` (`0` populated `structured_criteria`) and await human review (Stage 17.3.1 / Stage 17.6 manifests).

### Blocker 4 — No Controlled Launch / Batch Publication Runbook Executed
- By project governance rules across Stages 14–17.6, automated scripts were strictly prohibited from publishing or approving real university records without explicit human authorization.
- No pilot cohort (e.g., top 20–30 verified HEC-recognized universities) has yet been submitted, two-person approved, and published.
