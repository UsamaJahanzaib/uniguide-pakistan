# Stage 14.8 — Launch Readiness Audit

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## 1. Database & Publication State (`uniguide_test_6b`)

- **Draft Institutions:** `285` of `285` institutions remain in `draft` (`0` published).
- **Published Views (12/12):** `0` rows across all `published_*` views (`published_institutions`, `published_campuses`, `published_programs`, `published_program_offerings`, `published_eligibility_rules`, `published_current_admissions`, `published_historical_admissions`, `published_current_fee_schedules`, `published_historical_fee_schedules`, `published_fee_components`, `published_scholarships`, `published_accreditations`).
- **Baseline Integrity:** `30,486` total rows across `24` tables, Alembic `0005_stage9b_app_role`.

## 2. Prerequisites Before Students Can See Real University Data

1. **Controlled Data Corrections & Two-Person Approval (Stage 9D+):** Execute approved corrections (e.g., Stage 9C.2 manifest) and transition verified pilot institutions (AKU, KIU, NUST, UET Lahore, UoB) through `submit -> approve -> publish` with human sign-off.
2. **Production Infrastructure:** Provision PostgreSQL (`uniguide_app` + `uniguide_public_ro`), Redis (`RATE_LIMIT_STORAGE_URL`), valid `JWT_SECRET_KEY`, and strict `CORS_ALLOWED_ORIGINS`.
3. **Production Frontend Build:** Build with `VITE_APP_ENV=production`, non-localhost `VITE_API_BASE_URL`, and `VITE_USE_SYNTHETIC_DEV_DATA=false` (enforced by `env.ts`).
