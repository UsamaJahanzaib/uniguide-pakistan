# Stage 14.6 — Test Results

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## 1. Automated & Browser Verification Summary

| Check | Command / Target | Exit Code | Result |
| :--- | :--- | :--- | :--- |
| TypeScript Check | `npm.cmd run typecheck` | `0` | 0 errors |
| ESLint Check | `npm.cmd run lint` | `0` | 0 errors, 0 warnings |
| Project Type Build | `.\node_modules\.bin\tsc.cmd -b` | `0` | 0 errors |
| Frontend Regression & Stage 14.6 Suite | `node --test tests/stage14_1_2.test.mjs tests/stage14_4.test.mjs tests/stage14_5.test.mjs tests/stage14_6.test.mjs` | `0` | **17/17 passed** |
| Production Vite Build | `VITE_APP_ENV=production VITE_API_BASE_URL=https://api.uniguide.edu.pk/api/v1 VITE_USE_SYNTHETIC_DEV_DATA=false npm.cmd run build` | `0` | Built in `2.18s` |
| Backend Unit & Workflow Tests | `scratch/.venv/Scripts/python.exe -m pytest tests/test_stage10_11_unit.py` | `0` | **6 passed** in `1.08s` |
| Browser Verification (`/fees`, `/scholarships`, Profile Tabs) | `http://localhost:3000/` (subagent `983eedad-c52c-4b6e-b95e-03e2eb5f7488`) | `0` | All filters, pagination, reload/back URL sync, invalid query recovery, empty/500 error states, profile tabs, and Tablet/Mobile (`768x1024`, `390x844`) passed with `0` unexpected console errors and `0` horizontal overflow |
