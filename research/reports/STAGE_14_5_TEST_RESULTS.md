# Stage 14.5 — Test Results

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## 1. Automated & Browser Verification Summary

| Check | Command / Target | Exit Code | Result |
| :--- | :--- | :--- | :--- |
| TypeScript Check | `npm.cmd run typecheck` | `0` | 0 errors |
| ESLint Check | `npm.cmd run lint` | `0` | 0 errors, **0 warnings** |
| Project Type Build | `.\node_modules\.bin\tsc.cmd -b` | `0` | 0 errors |
| Frontend Regression & Stage 14.5 Tests | `node --test tests/stage14_1_2.test.mjs tests/stage14_4.test.mjs tests/stage14_5.test.mjs` | `0` | **13/13 passed** |
| Production Vite Build | `VITE_APP_ENV=production VITE_API_BASE_URL=https://api.uniguide.edu.pk/api/v1 VITE_USE_SYNTHETIC_DEV_DATA=false npm.cmd run build` | `0` | Built in `2.05s` |
| Backend Unit & Workflow Tests | `scratch/.venv/Scripts/python.exe -m pytest tests/test_stage10_11_unit.py` | `0` | **6 passed** in `0.96s` |
| Browser Verification (`/admissions`, Modal, `/programs/:id`) | `http://localhost:3000/admissions` (subagent `82e1f773-1dfc-4314-b62c-d10fd559173c`) | `0` | All 6 admission states, Modal `Escape`/backdrop/focus return, invalid URL recovery, `EmptyState`, `structured_criteria`, and Tablet/Mobile (`768x1024`, `390x844`) passed with `0` console errors |
