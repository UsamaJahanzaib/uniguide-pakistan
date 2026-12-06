# Stage 17.4.4 — Program Matching Validation Report

**Date:** 2026-12-05  
**Component:** [program_matcher.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/program_matcher.py)

---

## 1. Validation Results
- **False Positives:** **0** observed across all 18 synthetic profiles and 9 live API scenarios (`Bachelor of Software Engineering` never matched `BS Psychology`, `Bachelor of Design`, or `BS Computer Science`; `"Bachelor of"` returned `0` candidates; `"BS Quantum Astrology"` returned `0` candidates).
- **Live API Degree Checks (`uniguide_preview_dev`):**
  - `BS Software Engineering` (ICT Islamabad): `36` offerings evaluated -> `Air University`, `COMSATS Islamabad`, `NUML Islamabad`.
  - `BS Computer Science` (Lahore Punjab): `60` offerings evaluated -> `COMSATS Lahore`, `University of the Punjab`, `UET Lahore`.
  - `BS Psychology` (ICT Islamabad): `32` offerings evaluated -> `Air University`, `COMSATS Islamabad`, `NUML Islamabad`.
  - `BS Artificial Intelligence` (ICT Islamabad): `39` offerings evaluated -> `Air University`, `COMSATS Islamabad`, `NUST Islamabad`.

## 2. Defect Discovered (False Negative — `MEDIUM`)
- **`DEF-17.4.4-01` (`MEDIUM`):** Live probe `EE_KARACHI_SINDH` (`BS Electrical Engineering` in `Karachi, Sindh`) returned `0` recommendations even though `uniguide_preview_dev` contains `('National University of Computer & Emerging Sciences', 'Bachelor of Science (Electrical Engineering)', 'Karachi', 'Sindh')`.
  - **Cause:** `normalize_program_text('Bachelor of Science (Electrical Engineering)')` produces `'bachelor of science electrical engineering'` (without `'in'`), which is not in `bs_electrical_engineering.approved_aliases`.
  - **Recommended Fix (for next code stage):** Add `bachelor of science <discipline>` (without `'in'`) or strip `bachelor of science` prefix before checking `core_title` against canonical aliases.
