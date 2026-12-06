# Stage 9C.2 — AKU Fee Correction Package (`STAGE_9C_2_AKU_FEE_CORRECTION_PACKAGE.md`)

**Verification Baseline:** `2026-12-03`  
**Institution ID:** `209bfe73-b7cc-5252-88a7-80f15aef6e38` (Aga Khan University)  
**Manifest Entries:** `26` `fee_schedule` entries in [STAGE_9C_2_PROPOSED_CORRECTIONS.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/exports/STAGE_9C_2_PROPOSED_CORRECTIONS.json) (`ADD_CANDIDATE: 24`, `HISTORICAL_ONLY: 1`, `BLOCKED_BY_MISSING_EVIDENCE: 1`)

---

## 1. Summary of Proposed AKU Fee Corrections (Zero DB Writes Performed)

1. **Missing Components for `ASDH`, `MECD`, `MPhil-BBS` (`0` DB components):**
   - `ADD_CANDIDATE` for `2026-2027` Residential (`PKR`) mandatory components (`Admission Fee`, `Security Deposit (Refundable)`, `Student Health Fees`, `Graduation Fee`, `Student Activity Fee`, `Physical Examination`, `Hostel Fee`, `Hostel AC`, `Tuition Fee`) extracted from Page 1 of each PDF (`HTTP 200`, `2026-12-03T23:02:58`–`03:40+05:00`).
2. **Existing Tuition-Only Records (`9` matching PDFs: `MBBS`, `MHPE`, `MHPM`, `MSc-EB`, `MSHDS`, `MSHM`, `MSPH`, `PhD-HS`, `mbioethics`):**
   - `ADD_CANDIDATE` for missing mandatory non-tuition components (`Admission Fee`, `Security Deposit`, `Student Health Fees`, `Graduation Fee`, `Student Activity Fee`, `Physical Examination`, plus `Student Immunization Fees 16,000 PKR` for `MSHDS`/`MSHM`/`MSPH`).
3. **Missing Non-Residential (`USD`) Schedules (`12` PDFs):**
   - `ADD_CANDIDATE` to create separate `USD` `fee_schedules` + `fee_components` (never combined with `PKR` schedules).
4. **Provisional `2027–2028**` Schedules:**
   - Not promoted to confirmed current fees; flagged provisional (`**` subject to revision).
5. **`PhD-HS` `2027–2028` Tuition (`"To be updated"`):**
   - `BLOCKED_BY_MISSING_EVIDENCE` (`fee-structure-PhD-HS.pdf`, Page 1) — never converted to `0`.
6. **Historical `MEd` `2023-24 (Stale)` Schedule:**
   - `HISTORICAL_ONLY` (`RETAIN` separated from `2026-27` current fees).
