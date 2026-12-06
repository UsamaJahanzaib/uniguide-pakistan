# Stage 17.4.3 — Regression Test & Browser Verification Report

**Date:** 2026-12-05  
**Test File:** [test_stage17_4_3_matching_regression.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/tests/test_stage17_4_3_matching_regression.py)

---

## 1. Automated Test Execution
- **`pytest tests/test_stage17_4_3_matching_regression.py tests/test_stage17_4_career_guidance.py -v`:** **29 passed, 0 failed** (`1.76s`) — covering all `16` mandatory Stage 17.4.3 regression cases + `13` Stage 17.4 cases using isolated synthetic fixtures (`0` mutations to `uniguide_test_6b` or `uniguide_preview_dev`).
- **Frontend Build (`tsc -b && vite build`):** Passed (`0` errors, `5.44s`).

---

## 2. Live Browser Verification (`http://localhost:3000/career-guide`)
Input: `FSc (Pre-Engineering)`, `880/1100` (`80.00%`), `Bachelor of Software Engineering`, `Province = ICT`, `City = Islamabad`, `Willing to relocate = false`, `Entry Test = Not Taken / Unknown`:
1. **Air University** — `Bachelor of Software Engineering (PEC)` (`Main Campus`, `Islamabad`, `ICT`) — `75.5 / 100` (`INSUFFICIENT INFORMATION (UNVERIFIED)`)
2. **COMSATS University, Islamabad** — `BS Software Engineering` (`COMSATS University, Islamabad — Main Campus`, `Islamabad`, `ICT`) — `73.0 / 100` (`INSUFFICIENT INFORMATION (UNVERIFIED)`)
3. **National University of Modern Languages** — `BS Software Engineering` (`Main Campus`, `Islamabad`, `ICT`) — `65.5 / 100` (`INSUFFICIENT INFORMATION (UNVERIFIED)`)

Zero Psychology, zero Bachelor of Design, and zero COMSATS Abbottabad results appeared.
