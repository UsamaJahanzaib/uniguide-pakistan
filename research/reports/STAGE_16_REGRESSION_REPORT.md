# Stage 16 — Regression Report (`STAGE_16_REGRESSION_REPORT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 16 — Automated & Database Integrity Regression  
**Date:** 2026-12-05  

---

## 1. Frontend Automated Regression

| Check | Command | Result |
| :--- | :--- | :--- |
| TypeScript | `npm.cmd run typecheck` (`tsc --noEmit`) | **PASS** (exit 0) |
| ESLint | `npm.cmd run lint` (`eslint .`) | **PASS** (exit 0) |
| Production Build | `npm.cmd run build` (`tsc -b && vite build`) | **PASS** (`1755` modules, `3.40s`) |
| Unit & Integration Tests | `node --test tests/stage14_1_2.test.mjs tests/stage14_4.test.mjs tests/stage14_5.test.mjs tests/stage14_6.test.mjs tests/stage14_7.test.mjs tests/stage14_8_phase2.test.mjs tests/stage15_2_province_filter.test.mjs tests/stage15_3_preview.test.mjs tests/stage16_ui.test.mjs` | **36 passed, 0 failed, 0 skipped** (`1244.60ms`) |

---

## 2. Backend & Database Integrity Check (`uniguide_test_6b`)

- **Backend & DB:** Zero backend or database files were modified.
- **Post-Stage 16 `db_safety_check.py`:** `uniguide_test_6b`, Alembic `0005_stage9b_app_role`, `24` tables, `30,486` total rows, `285` `draft` institutions, `0` rows in all `12` `published_*` views, `14` inactive users, `68` audit events (**100% unchanged**).
