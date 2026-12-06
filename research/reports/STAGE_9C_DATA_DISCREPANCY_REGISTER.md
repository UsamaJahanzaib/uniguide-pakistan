# Stage 9C — Data Discrepancy Register (`STAGE_9C_DATA_DISCREPANCY_REGISTER.md`)

**Verification Baseline:** `2026-12-03`  
**Note:** Zero records were modified in `uniguide_test_6b`. All discrepancies below are logged for controlled Stage 9D remediation.

---

## 1. Discrepancy Register

| Entity ID | Entity Type | Field | Previously Stored Value | Newly Observed Value (`2026-12-03`) | Source URL & Retrieved At | Outcome | Reviewer Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `209bfe73-b7cc-5252-88a7-80f15aef6e38` (AKU) | `admission_cycles` | `admission_status` (`dl=2026-12-01`) | `open` | Deadline `2026-12-01` passed; `key-dates/Pages/pakistan.aspx` `404` | `https://www.aku.edu/admissions/key-dates/Pages/pakistan.aspx` (`2026-12-03T22:55:51+05:00`) | **VERIFIED_CONTRADICTORY** | Stale `open` claim; must transition to `closed` / `stale_open_claim` |
| `7a975345-0830-5259-abd8-9c30df63eca5` (NUST) | `admission_cycles` | `admission_status` (`Spring 2027`, `dl=2026-11-27`) | `open` | `"New registration is currently not open"`, `"last date ... 27 Nov 2026"` | `https://phdadmission.nust.edu.pk/` (`2026-12-03T22:55:42+05:00`) | **VERIFIED_CONTRADICTORY** | Stale `open` claim; officially closed on `2026-11-27` |
| `3f29d034-a1b0-5fa5-9850-cd272f6aa462` (UET) | `admission_cycles` | `admission_status` (`Fall 2026`, `dl=2026-11-30`) | `open` | `"ADP Applications Closed"` / `"1st Merit List for ADP Fall 2026 is Live"` | `https://admission.uet.edu.pk/program/2` (`2026-12-03T22:55:37+05:00`) | **VERIFIED_CONTRADICTORY** | Stale `open` claim; officially closed |
| `96c1b478-49e9-5d1c-ab02-abaf1b99b166` (KIU) | `admission_cycles` | `admission_status` (`Fall 2026`, `dl=None`) | `open` | First Merit List SCET fee window `03 Dec 2026 to 08 Dec 2026` | `https://admissions.kiu.edu.pk/` (`2026-12-03T22:55:37+05:00`) | **VERIFIED_CONTRADICTORY** | Application intake closed; merit-list fee window active |
| `2c1ba65d-8149-53e4-b08b-2ec5e86ae049` (UoB) | `fee_schedules` | Count | `0` schedules | HTTPS `/fee-structure/` timed out (`ConnectTimeout`); HTTP root lacks schedule | `https://www.uob.edu.pk/fee-structure/` (`2026-12-03T22:55:56+05:00`) | **SOURCE_UNAVAILABLE** | Fee data remains missing; publication blocker persists |
| `2c1ba65d-8149-53e4-b08b-2ec5e86ae049` (UoB) | `campuses` (`Kharan`) | `hec_recognition_status` | `restricted` (`w.e.f. 14-01-2024 to 31-01-2025`) | No renewal observed on `HEC-recognized-Campuses.aspx` | `https://www.hec.gov.pk/english/universities/Pages/DAIs/HEC-recognized-Campuses.aspx` (`2026-12-03T22:55:52+05:00`) | **VERIFIED_HISTORICAL** | Recognition window expired `2025-01-31` |
| All 5 Pilot Institutions | `campuses` (all 5 `main_campus` rows) | `hec_recognition_status` | `unverified` | Parent institutions are `recognized` on HEC directory | `https://www.hec.gov.pk/english/universities/Pages/recognised.aspx` (`2026-12-03T22:55:53+05:00`) | **VERIFIED_CONTRADICTORY** | Main-campus recognition flag needs controlled reconciliation |
| `3f29d034-a1b0-5fa5-9850-cd272f6aa462` (UET) | `program_offerings` | `campus_id` (`9` rows) | `NULL` (`unresolved_campus`) | Preserved `NULL` | DB snapshot (`2026-12-03`) | **REQUIRES_MANUAL_REVIEW** | Do not fabricate campus links |
| All 5 Pilot Institutions | `institutions` | `chartered_by` | `NULL` | Not extracted into structured field | HEC pages (`2026-12-03T22:55:52`–`53+05:00`) | **REQUIRES_MANUAL_REVIEW** | Manual charter authority verification needed |
