# Stage 17.4.4 — Regression Test & Browser Validation Report

**Date:** 2026-12-05  
**Test Suite:** [test_stage17_4_4_broad_validation.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/tests/test_stage17_4_4_broad_validation.py)

---

## 1. Automated & Live API Results
- **`pytest tests/test_stage17_4_4_broad_validation.py -v`:** **21 passed, 0 failed** (`1.63s`) — 18 synthetic student profiles + scoring determinism + program matching + public/preview isolation.
- **Live API Probe (`stage17_4_4_live_probe.py`):** Verified `SE_ICT_ISB_STRICT` (`3`), `SE_ABBOTTABAD_KPK` (`2`), `CS_LAHORE_PUNJAB` (`3`), `PSY_ISB_ICT` (`3`), `AI_ISB_ICT` (`3`), `BBA_PUBLIC_LAHORE` (`2`), `GENERIC_BACHELOR_OF` (`0`), `NONEXISTENT_DEGREE` (`0`), `PUBLIC_ISOLATION` (`0`), and uncovered `EE_KARACHI_SINDH` (`0` — `DEF-17.4.4-01`).

## 2. Browser MCP Validation (`http://localhost:3000/career-guide`)
- **2-Result & Abbottabad Flow:** Blocked invalid marks `1200/1100` (`"Obtained marks cannot exceed total marks."`); `850/1100` + `BS Software Engineering` + `Abbottabad, Khyber Pakhtunkhwa` returned `2` results (`COMSATS Abbottabad` `75.5/100`, `UET Abbottabad` `65.5/100`) with `INSUFFICIENT INFORMATION (UNVERIFIED)` and `2 of up to 3` notice.
- **0-Result Flow:** `BS Quantum Astrology` returned `0` results with `"No Qualifying University Recommendations Found"` and 4 next steps.
- **UI Defect Discovered (`DEF-17.4.4-03`, `LOW`):** Stepping back through Step 4 via `"Edit Profile"` reset the Province `<Select>` value to `"Any"` on Step 6 Review.
