# Stage 17.4.5 — Regression Test Report

**Date:** 2026-12-05

---

## 1. Backend Regression Suites
1. **`pytest tests/ -v` (in `backend/`):** **69 passed, 0 failed** (`2.92s`):
   - `test_stage17_4_5_defect_fixes.py`: `10` passed (`DEF-17.4.4-01` & `DEF-17.4.4-02`)
   - `test_stage17_4_4_broad_validation.py`: `21` passed
   - `test_stage17_4_3_matching_regression.py`: `16` passed
   - `test_stage17_4_career_guidance.py`: `13` passed
   - `test_stage15_3_preview.py`: `3` passed
   - `test_stage10_11_unit.py`: `6` passed
2. **`pytest -q` (root `../tests` against `uniguide_pytest_isolated`):** **17 passed, 0 failed** (`4.93s`).

## 2. Frontend Build, Lint & Browser MCP
- **`tsc -b && vite build`:** Passed (`0` errors, `2.94s`).
- **`eslint .`:** Passed (`0` errors, `0` warnings).
- **Browser MCP (`http://localhost:3000/career-guide`):** Verified `BS Electrical Engineering` + `Karachi, Sindh` (`FAST-NUCES Karachi` rendered) and `Edit Profile` state persistence (`Sindh / Karachi` persisted; intentional update to `Punjab / Lahore` persisted; `0` console errors).
