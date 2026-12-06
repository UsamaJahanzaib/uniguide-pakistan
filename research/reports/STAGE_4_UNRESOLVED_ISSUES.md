# Stage 4 — Unresolved Issues & Preserved Limitations Register

All limitations below are **intentionally preserved** without fabrication or silent cleanup.

## 1. Stage 1 Unresolved Items
1. **`59` `classification_pending` Institutions:** Non-university DAIs/institutes in `institutions.csv` require manual charter-type classification before strict `university` vs `dai` filtering.
2. **`18` `needs_review` / `5` `suspended` Institutions:** Including `Preston University, Kohat` (`active`, `needs_review`) sharing `http://www.preston.edu.pk` with `Preston University, Karachi` (`suspended`, `needs_review`), plus `9656728e` (`https://www.under%20process.pk/`) and `8e6a7b08` (`http://www.hec.gov.pk`).
3. **Main Campuses Not Modeled in `campuses.csv`:** Main campuses exist only as `institutions.csv` rows; must be synthesized in Stage 5 ETL.

## 2. Stage 2 Preserved Limitations
1. **NCH (National Council for Homeopathy):** Directory blocked by Cloudflare 403 (`0` records extracted); manual verification required.
2. **HEC Full Pakistan Qualification Register (PQR / IPFU):** Institutional-login gated; only the `4,734` Level 7–8 (MS/MPhil/PhD) NOC PDF records are extracted. PowerBI dashboard aggregate counts are not independently exportable.
3. **PEC Post-106th EAB Gap:** Accreditation records after the 106th EAB meeting (and structured batch-level updates for 61 Zero/Interim entries) remain partially unextracted where PDFs/portals were not updated.
4. **Unmatched Affiliated Colleges & External Entities (`2,537` crosswalk tuples):** `1,929` affiliated/constituent colleges, `513` unresolved entities, and `95` foreign/external entities in `stage2_entity_crosswalk.csv` have no `institutions.csv` parent UUID.

## 3. Stage 3 Pilot Preserved Limitations
1. **P20 MUET (Mehran UET):** `muet.edu.pk` blocked by Cloudflare 403 during direct retrieval; `0` eligibility rules extracted, partial fee/admission gaps.
2. **P06 UoB (University of Balochistan):** `uob.edu.pk` DNS resolution failures during Stage 3; limited program/fee verification.
3. **P03 NUST & P11 UAF:** `nust.edu.pk` connection resets and `uaf.edu.pk` expired SSL certificate caused partial manual/fallback reliance.
4. **Stale Fee & Admission Dates:** Several pilot institutions publish 2023–2025 fee schedules or closed/historical admission cycles rather than 2026/2027 figures; `academic_session` is preserved verbatim so stale figures are never mislabeled as current.
5. **Stage 3 Structural Defects for Stage 5 ETL:**
   - `316` duplicate `(institution_id, official_title, "")` keys (`558` extra rows) and `0/3,152` populated `campus_id` values.
   - `134/182` `eligibility_rules.csv` rows have blank `offering_id` and no `institution_id` column.
   - `2` malformed URLs (`http://School of Social Sciences &amp; Humanities`) in `programs.csv` & `program_offerings.csv` rows 1295–1296.
   - `program_offerings.admission_status` (`3,152` blank) and `admission_cycles.cycle_name` (`61` blank).
