# Stage 5C — Publication-Safety Gate Tests (PostgreSQL 16.6)

**Database Tested:** `uniguide_stage5b_test` on isolated PostgreSQL 16.6 (`127.0.0.1:55432`)  
**Machine-Readable Results:** [STAGE_5C_VALIDATION_RESULTS.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_5C_VALIDATION_RESULTS.json)  
**Reference Date:** `2026-12-02`

## 14 Publication-Safety SQL Gate Results

| # | Gate | SQL Query | Expected Behavior | Actual Count | Unsafe Excluded? | False Positives / Negatives |
| ---: | :--- | :--- | :--- | ---: | :--- | :--- |
| 1 | Recognized active universities | `SELECT COUNT(*) FROM institutions WHERE operational_status = 'active' AND verification_status = 'official_listed';` | Exclude `5` suspended and `13` `needs_review` | **267** | Yes (`18` excluded) | `59` of `267` have `institution_type = classification_pending` (must carry type caveat) |
| 2 | Recognized physical campuses | `SELECT COUNT(*) FROM campuses WHERE is_main_campus = FALSE AND hec_recognition_status = 'recognized' AND operational_status = 'active';` | Exclude `study_center`, `SSC`, `closed`, `restricted`, `suspended`, `unverified` | **125** | Yes (`375` non-recognized/main excluded) | None |
| 3 | Unresolved / `needs_review` universities | `SELECT COUNT(*) FROM institutions WHERE verification_status = 'needs_review';` | Isolate `needs_review` (incl. `5` suspended) | **18** | Yes | None |
| 4 | Programs at specific campus (COMSATS Lahore) | `SELECT COUNT(*) FROM program_offerings o JOIN campuses c ON o.campus_id = c.record_id JOIN institutions i ON o.institution_id = i.record_id WHERE i.canonical_name LIKE 'COMSATS%' AND c.normalized_name = 'Lahore';` | Return only verified COMSATS Lahore offerings | **51** | Yes | None |
| 5 | Offerings with unresolved campus | `SELECT COUNT(*) FROM program_offerings WHERE campus_id IS NULL AND campus_resolution_status = 'unresolved_campus';` | Isolate `20` unverified subsites | **20** | Yes | None |
| 6 | Currently accredited programs | `SELECT COUNT(*) FROM program_accreditations WHERE status_normalized = 'accredited' AND verification_status != 'expired';` | Exclude `not_accredited`, `fake`, `expired`, `stopped`, `compliant_listed`, `recognized_college` | **6,414** | Yes (`4,374` non-accredited/blocked/conditional excluded) | **Caution:** `1,117` have pre-2026 NCEAC bounds & `3,478` are undated (`1,819` have current bounds); UI must show validity warnings |
| 7 | Restricted/expired/withdrawn/fake/non-accredited | `SELECT COUNT(*) FROM program_accreditations WHERE status_normalized IN ('not_accredited', 'fake_unrecognized', 'expired', 'suspended_or_stopped', 'noc_declined_or_withdrawn');` | Catch all hard-blocked records | **361** | Yes | Plus `71` `needs_review`/`unknown` (`432` total blocked/review) |
| 8 | Current admissions | `SELECT COUNT(*) FROM admission_cycles WHERE admission_status = 'open' AND application_deadline_date >= DATE '2026-12-02';` | Exclude `closed`, `stale_open_claim`, `undated_open` | **13** | Yes (`11` stale/undated `open` excluded) | None (`6` `announced` are `upcoming`) |
| 9 | Historical / stale / closed admissions | `SELECT COUNT(*) FROM admission_cycles WHERE admission_status = 'closed' OR (admission_status = 'open' AND application_deadline_date < DATE '2026-12-02');` | Catch closed + `6` stale `open` claims | **30** | Yes | None |
| 10 | Current/recent fee schedules (2025–2027) | `SELECT COUNT(*) FROM fee_schedules WHERE academic_session ~ '(2025\|2026\|2027)';` | Identify recent sessions | **792** | Yes (`1` pre-2025 excluded) | Session-year label required in UI |
| 11 | Stale or undated fee schedules | `SELECT COUNT(*) FROM fee_schedules WHERE academic_session IS NULL OR academic_session !~ '(2025\|2026\|2027)';` | Catch pre-2025 or undated fees | **1** | Yes | None |
| 12 | Scholarships (missing deadline field) | `SELECT COUNT(*) FROM scholarships;` | All `226` are institution-level | **226** | N/A | Schema has no `deadline_date`; display as ongoing/session-dependent |
| 13 | Suspended institutions | `SELECT COUNT(*) FROM institutions WHERE operational_status = 'suspended';` | Isolate all `5` suspended HEIs | **5** | Yes | None |
| 14 | Classification-pending institutions | `SELECT COUNT(*) FROM institutions WHERE institution_type = 'classification_pending';` | Isolate `59` pending HEIs | **59** | Yes | None |
