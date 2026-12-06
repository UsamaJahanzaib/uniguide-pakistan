# Stage 17.4.5 — Defect 01: Program Title Normalization (`DEF-17.4.4-01`)

**Date:** 2026-12-05  
**File Modified:** [program_matcher.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/program_matcher.py)

---

## 1. Root Cause
`PREFIX_STRIP_RE` required `"in"` after `"bachelor of science"` (`bachelor(?:'s|s)?\s+of\s+science\s+in`). Parenthesized catalog titles like `"Bachelor of Science (Electrical Engineering)"` normalized to `"bachelor of science electrical engineering"`, so `PREFIX_STRIP_RE` fell back to `"bachelor of"` and left `"science electrical engineering"` instead of `"electrical engineering"`.

## 2. Fix Implemented
Updated `PREFIX_STRIP_RE` to make `"in"` optional: `bachelor(?:'s|s)?\s+of\s+science(?:\s+in)?`.
- `"Bachelor of Science (Electrical Engineering)"` -> core `"electrical engineering"` -> matches `bs_electrical_engineering`.
- `"Bachelor of Science (Computer Science)"` -> core `"computer science"` -> matches `bs_computer_science`.
- `"Bachelor of Science (Artificial Intelligence)"` -> core `"artificial intelligence"` -> matches `bs_artificial_intelligence`.
- Strict separation preserved: `"Bachelor of Science (Electrical Engineering)"` never matches `BS Software Engineering`, `BS Computer Science`, `BS AI`, or `BS Psychology`.

## 3. Verification
- Unit & live API tests in [test_stage17_4_5_defect_fixes.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/tests/test_stage17_4_5_defect_fixes.py) passed (`test_def01_live_fast_karachi_ee_preview` confirmed FAST-NUCES Karachi `Bachelor of Science (Electrical Engineering)`).
- Browser MCP verified `BS Electrical Engineering` + `Karachi, Sindh` rendered FAST-NUCES Karachi (`1 of up to 3`).
