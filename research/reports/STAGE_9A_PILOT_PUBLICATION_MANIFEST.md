# Stage 9A — Pilot Publication Manifest (`STAGE_9A_PILOT_PUBLICATION_MANIFEST.md`)

**Date:** 2026-12-02  
**Target Database:** `uniguide_test_6b` (`0` real records published; all `285` institutions remain `draft`)

---

## 1. Proposed 5-Institution Pilot Manifest

| # | Institution ID & Name | Classification | Campuses | Programs | Source Verification | Accreditation Caveats | Admission & Fee Freshness | Missing / Unresolved Information | Publication Blockers | Recommended Decision |
| --- | --- | --- | ---: | ---: | --- | --- | --- | --- | --- | --- |
| 1 | **National University of Sciences & Technology (NUST)** (`7a975345-0830-5259-abd8-9c30df63eca5`) | ICT / Public / University | `2` | `128` | **PASS** (HEC + official URLs, `2026-11-27`) | `97` records (`NAEAC, NBEAC, NCEAC, PBC, PCATP, PEC, PMDC`): `16` expired, `33` undated; `Quetta` campus `restricted` in `recognition_records` | Admissions: `2026-27`, `2027-28` (`5` open/announced, `1` closed); Fees: `2025-26`, `2026-27` (`4` schedules) | `chartered_by` is `NULL`; `campuses.hec_recognition_status` has `0` `recognized`; `5/5` scholarships `is_ongoing=NULL` | **Soft Caveat:** Reconcile `campuses.hec_recognition_status` vs `recognition_records` before publishing | **CONDITIONAL APPROVAL** (after campus recognition flag reconciliation) |
| 2 | **Aga Khan University (AKU)** (`209bfe73-b7cc-5252-88a7-80f15aef6e38`) | Sindh / Private / University | `2` | `21` | **PASS** (HEC + official URLs, `2026-11-27`–`29`) | `12` records (`AHPC, PMDC`): `0` expired, **`12` undated**; London sub-campus foreign jurisdiction caveat | Admissions: `2027` (`4` open/announced); Fees: `2026-27`, `2027` + **`2023-24 (Stale)`** historical (`20` schedules) | `0` offering-linked eligibility rules (only `3` institution-wide); `2/2` scholarships `is_ongoing=NULL` | **None critical** (must retain historical tag on `2023-24 (Stale)` fees and undated accreditation caveat) | **APPROVE FOR PILOT** (with mandatory accreditation & historical caveats) |
| 3 | **University of Engineering & Technology, Lahore (UET Lahore)** (`3f29d034-a1b0-5fa5-9850-cd272f6aa462`) | Punjab / Public / University | `5` | `235` | **PASS** (HEC + official URLs, `2026-11-27`–`29`) | `141` records (`NAEAC, NCEAC, NTC, PCATP, PEC`): `25` expired, `15` undated; `4/5` campuses `hec_recognized` | Admissions: `2026-27` (`3` open/announced, `1` closed); Fees: `2026-27`, `Fall 2026` (`6` schedules) | **`9/247` offerings have `campus_id=NULL` (`unresolved_campus`)**; `4/4` scholarships `is_ongoing=NULL` | **Soft Blocker:** Resolve or explicitly caveat `9` `unresolved_campus` offerings & `1` unverified campus | **CONDITIONAL APPROVAL** (after campus resolution/caveat review) |
| 4 | **University of Balochistan (UoB)** (`2c1ba65d-8149-53e4-b08b-2ec5e86ae049`) | Balochistan / Public / University | `3` | `82` | **PARTIAL** (HEC + official URLs, `2026-11-27`–`28`; **no fee source**) | `34` records (`NACTE, NBEAC, NCEAC, PBC, PCP, PMDC`): `2` expired, `24` undated; `Kharan (w.e.f. 14-01-2024 to 31-01-2025)` `restricted` | Admissions: `2026-27` (`2` open/announced, `1` closed); **Fees: `0` schedules / `0` components** | **Complete absence of fee schedules (`0`)**; `Kharan` campus recognition window expired `31-01-2025`; `1/1` scholarship `is_ongoing=NULL` | **CRITICAL BLOCKER:** `0` verified fee schedules; expired `Kharan` campus recognition | **HOLD / DO NOT PUBLISH** (until fee data is collected & Kharan status verified) |
| 5 | **Karakurum International University (KIU)** (`96c1b478-49e9-5d1c-ab02-abaf1b99b166`) | Gilgit-Baltistan / Public / University | `4` | `101` | **PASS** (HEC + official URLs, `2026-11-27`–`29`) | `30` records (`NACTE, NAEAC, NCEAC, NTC, PEC`): `7` expired, `6` undated; `3/4` campuses `hec_recognized` | Admissions: `2026-27` (`1` open/announced, `2` closed); Fees: `Fall 2026 & Spring 2027` + **`Spring & Fall 2025 (Stale)`** (`8` schedules) | `1/4` sub-campus not `hec_recognized`; `5/5` scholarships `is_ongoing=NULL` | **None critical** (must separate `Spring & Fall 2025 (Stale)` fees and flag non-recognized sub-campus) | **APPROVE FOR PILOT** (with mandatory accreditation & historical caveats) |

---

## 2. Publication Completeness Checklist (Per Institution)

Before any pilot institution is transitioned from `draft` to `published` in Stage 9B+:
1. Official HEC directory URL and `official_website_url` present (`PASS` for all 5).
2. Zero orphaned FK relationships (`PASS` for all 5).
3. At least one verified `fee_schedule` with `source_url` (**FAIL for UoB** — `0` schedules).
4. Historical fee/admission records clearly separated from current records (`PASS` for AKU & KIU).
5. Campus-level `hec_recognition_status` reconciled against `recognition_records` (**ACTION NEEDED for NUST, UET Lahore, UoB, KIU**).
6. Scholarships with unknown `is_ongoing` retain `is_ongoing = NULL` and `VERIFY_SCHOLARSHIP_DEADLINE` (`PASS` for all 5).
7. Expired/undated `program_accreditations` explicitly flagged and never implied by HEC university recognition (`PASS` in schema/API).
