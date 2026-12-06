# Stage 17.5 — Regression Test Report

**Date:** 2026-12-05

---

## 1. Automated & Live Verification Results
- **Frontend Build (`tsc -b && vite build`):** Passed (`0` TypeScript errors, `2.90s`).
- **Frontend Lint (`eslint .`):** Passed (`0` errors, `0` warnings).
- **Backend Regression Suite (`pytest tests/ -q`):** **69 passed, 0 failed** (`3.91s`).
- **9-Journey Live API Matrix (`stage17_5_journey_matrix.py`):** Verified `J-01` through `J-09` covering `FSc Pre-Eng`, `FSc Pre-Med`, `ICS`, `A-Level`, `DAE`, `0/1/2/3` result counts, and `/public` isolation.
- **Database Integrity Before & After (`audit_dbs.py`):** `uniguide_test_6b` and `uniguide_preview_dev` remained identical (`25` tables, `30,487` total rows, `285` `draft`, `0` `published`).
