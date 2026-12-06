# Stage 14.3 — Test Results

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## 1. Automated Backend & Frontend Regression Suite

| Suite / Check | Command | Exit Code | Result |
| :--- | :--- | :--- | :--- |
| Backend Unit & Workflow Tests | `scratch/.venv/Scripts/python.exe -m pytest tests/test_stage10_11_unit.py` | `0` | **6 passed** in `1.20s` |
| Frontend Typecheck | `npm.cmd run typecheck` | `0` | 0 errors |
| Frontend ESLint | `npm.cmd run lint` | `0` | 0 errors, 0 warnings |
| Frontend Regression Tests | `node --test tests/stage14_1_2.test.mjs` | `0` | **7/7 passed** |
| Frontend Production Build | `VITE_APP_ENV=production VITE_API_BASE_URL=https://api.uniguide.edu.pk/api/v1 VITE_USE_SYNTHETIC_DEV_DATA=false npm.cmd run build` | `0` | Built in `3.60s` |
| Real FastAPI + Browser Integration | `http://localhost:3000` -> `http://127.0.0.1:8000/api/v1` | `0` | All 4 real-backend browser flows passed (`0` unexpected console errors) |
