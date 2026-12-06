# Stage 17.5 — Browser QA Report

**Date:** 2026-12-05  
**Target:** `http://localhost:3000/career-guide` (Desktop `1280x800` & Mobile `390x844`)

---

## 1. Browser Verification Summary (`dd40182d-07bf-43b6-8b41-d5b463b28a64`)
- **Full 6-Step Journey:** `FSc (Pre-Engineering)`, `880/1100` (`80.00%`), `BS Software Engineering`, `ICT`, `Islamabad`, `relocate = false`, `Entry Test = Not Taken Yet / Unknown` -> returned `3` Islamabad SE recommendations (`Air University` `75.5/100`, `COMSATS Islamabad` `75.5/100`, `NUML Islamabad` `68.0/100`).
- **10-Dimension Breakdown Table:** Expanded on Air University card; verified `10` rows (`3 SATISFIED`, `1 CONDITIONAL`, `6 UNKNOWN`) with `Requirement`, `Your Info`, `Status`, and `Documented Explanation`.
- **Compare Integration:** Added all `3` universities -> `Compare (3/3)` -> `/compare` rendered 3 aligned parallel columns.
- **University Profile:** Navigated to `/universities/air-university` and verified all 6 tabs loaded cleanly.
- **Mobile Responsiveness (`390x844`):** `0` horizontal overflow (`375.2px <= 390px`, `horizontalScrollDelta = 0`).
- **Previous Stage 17.4.4 / 17.4.5 Browser Checks:** Also verified `2`-result (`Abbottabad SE`), `1`-result (`Karachi EE`), `0`-result (`BS Quantum Astrology`), invalid marks blocking (`1200/1100`), and `Edit Profile` state persistence.
