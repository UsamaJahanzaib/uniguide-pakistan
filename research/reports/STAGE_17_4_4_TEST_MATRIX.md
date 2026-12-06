# Stage 17.4.4 — 18-Profile Test Matrix

**Date:** 2026-12-05  
**Test Suite:** [test_stage17_4_4_broad_validation.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/tests/test_stage17_4_4_broad_validation.py)

| Profile | Qualification | Subject Group | Marks | Degree Query | Location / Relocate | Sector | Test | Expected Top Status | Result |
| :--- | :--- | :--- | :---: | :--- | :--- | :---: | :---: | :--- | :---: |
| **P-01** | `fsc_pre_eng` | `pre_engineering` | 880/1100 | `BS Software Engineering` | Islamabad, ICT (`false`) | `both` | `NET 75%` | `ELIGIBLE` (`NUST`, `COMSATS`) | **PASS** |
| **P-02** | `fsc_pre_eng` | `pre_engineering` | 880/1100 | `Bachelor of Software Engineering` | Islamabad, ICT (`false`) | `both` | Missing | `CONDITIONALLY_ELIGIBLE` | **PASS** |
| **P-03** | `fsc_pre_med` | `pre_medical` | 850/1100 | `BS Software Engineering` | Islamabad, ICT (`false`) | `both` | `70%` | `CONDITIONALLY_ELIGIBLE` (`COMSATS` only; `NUST` excluded) | **PASS** |
| **P-04** | `ics` | `ics_math_physics` | 800/1100 | `BS Computer Science` | Lahore, Punjab (`false`) | `both` | `72%` | `ELIGIBLE` (`FAST-NUCES`) | **PASS** |
| **P-05** | `ics` | `ics_math_physics` | 820/1100 | `BS Artificial Intelligence` | Lahore, Punjab (`false`) | `both` | Missing | `INSUFFICIENT_INFORMATION` (`ITU Lahore`) | **PASS** |
| **P-06** | `fa` | `humanities` | 750/1100 | `BS Psychology` | Islamabad, ICT (`false`) | `both` | `65%` | `ELIGIBLE` (`Bahria`) | **PASS** |
| **P-07** | `icom` | `commerce` | 800/1100 | `BBA` | Lahore, Punjab (`false`) | `both` | `70%` | `ELIGIBLE` (`LUMS`) | **PASS** |
| **P-08** | `a_level` | `a_level_stem` | 850/1100 (IBCC) | `Bachelor of Computer Science` | Lahore, Punjab (`false`) | `both` | `78%` | `ELIGIBLE` (`FAST-NUCES`) | **PASS** |
| **P-09** | `dae` | `dae_tech` | 2200/3200 | `BS Electrical Engineering` | Karachi, Sindh (`false`) | `both` | `70%` | `ELIGIBLE` (`NED Karachi`) | **PASS** |
| **P-10** | `fsc_pre_eng` | `pre_engineering` | 770/1100 | `BS Software Engineering` | Abbottabad, KP (`false`) | `both` | `65%` | `ELIGIBLE` (`COMSATS Abbottabad`) | **PASS** |
| **P-11** | `fsc_pre_eng` | `pre_engineering` | 770/1100 | `BS Software Engineering` | Lahore, Punjab (`true`) | `both` | `70%` | `CONDITIONALLY_ELIGIBLE` (relocated) | **PASS** |
| **P-12** | `fsc_pre_eng` | `pre_engineering` | 700/1100 | `BBA` | Lahore, Punjab (`false`) | `public` | Missing | `[]` (LUMS is private) | **PASS** |
| **P-13** | `icom` | `commerce` | 850/1100 | `BBA` | Lahore, Punjab (`false`) | `private` | `70%` | `ELIGIBLE` (`LUMS`) | **PASS** |
| **P-14** | `fsc_pre_eng` | `pre_engineering` | 820/1100 | `BS Information Technology` | Islamabad, ICT (`false`) | `both` | Waived | `CONDITIONALLY_ELIGIBLE` (`QAU`) | **PASS** |
| **P-15** | `fsc_pre_eng` | `pre_engineering` | 480/1100 (43.6%) | `BS Software Engineering` | Islamabad, ICT (`false`) | `both` | Missing | `[]` (below min marks) | **PASS** |
| **P-16** | `fa` | `humanities` | 900/1100 | `BS Software Engineering` | Islamabad, ICT (`false`) | `both` | Missing | `[]` (missing Math/Physics) | **PASS** |
| **P-17** | `fsc_pre_eng` | `pre_engineering` | 880/1100 | `BS Aerospace Astrophysics` | Islamabad, ICT (`false`) | `both` | Missing | `[]` (unrecognized degree) | **PASS** |
| **P-18** | `fsc_pre_med` | `pre_medical` | 900/1100 | `BS Electrical Engineering` | Karachi, Sindh (`false`) | `both` | `80%` | `[]` (PEC EE excludes Pre-Med) | **PASS** |
