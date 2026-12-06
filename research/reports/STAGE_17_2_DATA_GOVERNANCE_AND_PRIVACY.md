# Stage 17.2 — Data Governance & Privacy (`STAGE_17_2_DATA_GOVERNANCE_AND_PRIVACY.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17.2 Part C & D — Governance, Visibility & Student Privacy  
**Date:** 2026-12-05  

---

## 1. Data Visibility & Publication Gate

- **Production (`/api/v1/public/career-guidance/*`):** Queries strictly `published_*` views via `uniguide_public_ro`. Currently `0` rows are published (`285` institutions in `draft`), so production recommendations cannot be served until verified institutions, programs, offerings, and eligibility rules pass two-person review.
- **Development Preview (`/api/v1/preview/career-guidance/*`):** Disabled by default, rejected when `APP_ENV=production`, reads `uniguide_preview_dev`, and marks every response `data_visibility_scope: "preview"` with persistent UI warnings.
- **Distinction Rules:** Never label draft, historical, or unverified data as current verified truth; never equate minimum eligibility with merit admission; never label any university `"Best University"`.

---

## 2. Student Privacy & Data Minimization

- **Stateless Evaluation by Default:** `POST /recommendations` evaluates the request payload in memory and returns the response without inserting student marks or profiles into PostgreSQL.
- **No Account Required:** Students do not log in to use Career Guidance; zero PII (`name`, `CNIC`, `phone`, `email`) is collected.
- **Structured Logging Redaction:** `structlog` middleware must **not** log request bodies containing `obtained_marks`, `total_marks`, or `entry_test_score`.
- **Cross-Student Isolation:** Stateless request-scoped evaluation guarantees zero possibility of one student seeing another student's profile.
