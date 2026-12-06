# Production Readiness Audit — Shortest Realistic Path to Launch

**Audit Date:** 2026-12-06  
**Strategy:** Controlled Pilot Launch (top 20–30 verified HEC-recognized universities first) rather than waiting for all 285 institutions.

---

## Phase 1 — Unblock Governance & Human Review (1–2 Weeks)
1. **Provision Active Governance Accounts:**
   - Create/activate at least 1 `admin`, 2 `researcher`, and 2 `reviewer` accounts (`is_active = true`) to satisfy the two-person approval rule (`submitted_by != approved_by`).
2. **Human Review & Approval of Eligibility Rules (Stage 17.6 Manifest):**
   - Review the `182` `eligibility_rules` and Stage 17.3.1 / 17.6 correction manifests.
   - Populate `structured_criteria` JSON on verified pilot-cohort rules and separate graduate vs. undergraduate wording.

## Phase 2 — Controlled Pilot Cohort Publication (1–2 Weeks)
1. **Select Pilot Cohort (20–30 Major Universities):**
   - Prioritize institutions that are `official_listed`, `active`, `university` (not `classification_pending`), with `recognized` HEC campuses and verified offerings.
   - Exclude `needs_review` (`18`), `suspended` (`5`), `fake_unrecognized` (`38` accreditation rows), and `unresolved_campus` (`20` offerings).
2. **Build Minimal Admin/Reviewer UI (or Controlled CLI/Admin Tooling):**
   - Either add a minimal authenticated `/admin` review queue UI in `frontend/` calling `/api/v1/admin/workflow/*`, or run an audited two-person CLI/API review workflow for the pilot cohort.
3. **Transition Pilot Cohort:**
   - `draft -> submitted -> approved -> published` for the pilot institutions, campuses, programs, offerings, and eligibility rules.
   - Verify `/api/v1/public/universities`, `/programs`, and `/career-guidance/recommendations` return live published data.

## Phase 3 — Production Infrastructure & Security Cutover (1 Week)
1. **Containerize & Deploy:**
   - Add `Dockerfile` (backend + frontend), managed PostgreSQL (with `uniguide_app` and `uniguide_public_ro` roles), managed Redis, and reverse proxy with HTTPS/TLS.
2. **Set Production Environment Variables:**
   - `APP_ENV=production`, `ENABLE_PREVIEW_MODE=false`, strong 32+ char `JWT_SECRET_KEY`, `RATE_LIMIT_STORAGE_URL=rediss://...`, explicit `CORS_ALLOWED_ORIGINS`, and production `VITE_API_BASE_URL`.
3. **Operational Readiness:**
   - Configure automated daily PostgreSQL backups, health check monitoring (`/api/v1/health`), and error alerting before opening public traffic.
