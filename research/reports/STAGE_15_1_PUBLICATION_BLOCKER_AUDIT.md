# Stage 15.1 — Publication Blocker Audit (`STAGE_15_1_PUBLICATION_BLOCKER_AUDIT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.1 — Diagnose the University Publication Bottleneck (Read-Only)  
**Date:** 2026-12-05  
**Database Audited:** `uniguide_test_6b` (`127.0.0.1:55432`, Alembic `0005_stage9b_app_role`)  

---

## 1. Executive Summary & Verified Root Cause

The live public website returns zero universities (`"No published universities match your filters."`) because **100% of records across all publishable tables remain in `publication_state = 'draft'`** with **zero workflow submissions (`submitted_by = 0`), zero first-review approvals (`approved_by = 0`), zero published timestamps (`published_at = 0`), and zero rows in `entity_revisions`**.

Because all 12 `published_*` PostgreSQL views (`uniguide_public_ro`) strictly enforce `publication_state = 'published'` (plus `operational_status = 'active'` and `verification_status = 'official_listed'` for `published_institutions`), every public endpoint legitimately returns `items: []` (`total: 0`).

In addition, this audit identified **three operational/data-completeness blockers** that must be respected during remediation:
1. **No Active Workflow Users (`users` table):** All `14` accounts in `users` (`7` `researcher`, `7` `reviewer`) have `is_active = False`, and there are `0` `admin` accounts. Two-person review cannot be executed via `/api/v1/admin/workflow/...` until active `researcher` and `reviewer`/`admin` accounts are provisioned or activated.
2. **Stage 1 Directory-Only Coverage on 265/285 Institutions:** While `267` institutions pass the `published_institutions` base gates (`active` + `official_listed`), `265` of `285` institutions have `0` programs and `synthesized_main_campus_placeholder` campuses (`operational_status = 'unknown'`, `hec_recognition_status = 'unverified'`). Only `20` institutions have deep Stage 3 research (`programs > 0`, `documented_stage3_main_campus`).
3. **Unapproved 365-Entry Correction Manifest:** Stage 9D.1's `365`-entry correction register (`STAGE_9D_1_CORRECTION_REVIEW_REGISTER.json`) has `0` `APPROVED` entries (`DEFERRED: 204`, `NEEDS_MORE_EVIDENCE: 134`, `PENDING: 27`), concentrated on 5 Stage 9C.2 audit institutions (`AKU`, `KIU`, `NUST`, `UET Lahore`, `UoB`).

---

## 2. Database State vs. Stage 14.8 Baseline

| Metric | Stage 14.8 Baseline | Stage 15.1 Observed | Delta |
| :--- | :---: | :---: | :---: |
| Database / Alembic | `uniguide_test_6b` / `0005_stage9b_app_role` | `uniguide_test_6b` / `0005_stage9b_app_role` | `0` |
| Total Tables / Total Rows | `24` / `30,486` | `24` / `30,486` | `0` |
| `institutions` Total / `draft` | `285` / `285` | `285` / `285` | `0` |
| All 12 `published_*` Views | `0` rows across all 12 | `0` rows across all 12 | `0` |
| `entity_revisions` | `0` | `0` | `0` |
| `audit_events` / `change_log` | `68` / `1,368` | `68` / `1,368` | `0` |

### 2.1 Institution Lifecycle, Verification & Recognition Breakdown (`285` Total)

| `publication_state` | `operational_status` | `verification_status` | Recognition (`recognition_records`) | Count |
| :--- | :--- | :--- | :--- | :---: |
| `draft` | `active` | `official_listed` | `recognized` (`official_listed`) | **267** |
| `draft` | `active` | `needs_review` | `unverified` (`needs_review`) | **13** |
| `draft` | `suspended` | `needs_review` | `suspended` (`needs_review`) | **5** |

- `official_website_url` populated: `284 / 285`
- `detail_source_url` populated: `285 / 285`
- `fact_verifications`: `267` `official_listed`, `18` `needs_review`

### 2.2 Child Entity Publication & Verification States

- **`campuses` (`500`):** `100%` `draft`. Breakdown: `260` `synthesized_main_campus_placeholder` (`unverified`, `unknown`), `125` `stage1_hec_directory` (`recognized`, `active`), `34` `not_applicable` (`active`), `20` `documented_stage3_main_campus` (`unverified`, `active`), `17` `restricted` (`active`), `15` `upgraded`, `14` `suspended`/`closed`, `8` `restricted` (`unknown`), `5` `suspended` (`unknown`, placeholder), `2` `merged`.
- **`programs` (`2,621`):** `100%` `draft`, `100%` `official_listed` (across `20` institutions).
- **`program_offerings` (`3,152`):** `100%` `draft`, `100%` `official_listed` (`2,386` `verified_main_campus`, `575` `verified_stage1_sub_campus`, `157` `verified_city_site_of_main`, `20` `unresolved_campus`, `14` `virtual_online`).
- **`program_accreditations` (`10,788`):** `100%` `draft` (`10,141` `official_listed`, `605` `needs_review`, `42` `expired`).
- **`admission_cycles` (`61`):** `100%` `draft` (`24` `open`, `24` `closed`, `7` `not_announced`, `6` `announced`).
- **`eligibility_rules` (`182`):** `100%` `draft`, `100%` `official_listed`.
- **`fee_schedules` (`793`) & `fee_components` (`2,562`):** `100%` `draft`, `100%` `official_listed`.
- **`scholarships` (`226`):** `100%` `draft` (`95` `need_based`, `63` `other`, `40` `merit`, `15` `regional`, `11` `external`, `1` `disability`, `1` `sports`).

### 2.3 Audit Events & Workflow Submission State

- `institutions.submitted_by` / `submitted_at` / `approved_by` / `approved_at` / `published_at`: **all `0`**.
- `audit_events` (`68` total) reflects historical Stage 8A/8B integration test activity (`LOGIN_SUCCESS: 14`, `SUBMIT: 14` institution + `7` revision, `APPROVE: 7` institution + `6` revision, `REJECT: 7`, `PUBLISH: 7` institution + `6` revision) rather than live institutional submissions.
- `users` (`14` total): `7` `researcher` (`is_active = False`), `7` `reviewer` (`is_active = False`).

---

## 3. Publication Workflow & Eligibility Gates (`PublicationService`)

Verified in [publication.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/publication.py) and [STAGE_6A1_PUBLICATION_VIEWS.sql](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_6A1_PUBLICATION_VIEWS.sql):

1. **Mandatory State Machine:** `draft` -> `submitted` (by `researcher`/`reviewer`/`admin`) -> `approved` (by a **different** `reviewer`/`admin`; `TWO_PERSON_VIOLATION` 403 if `submitted_by == actor.user_id`) -> `published` (requires non-null `approved_by` and `approved_at`).
2. **View-Level Publication Gates:**
   - `published_institutions`: `operational_status = 'active'`, `verification_status = 'official_listed'`, `publication_state = 'published'`.
   - `published_campuses`: parent in `published_institutions`, `publication_state = 'published'`, and either non-main campus `recognized`+`active` OR main campus `documented_stage3_main_campus`+`active`.
   - `published_programs` / `published_program_offerings` / `published_accreditations` / `published_current_admissions` / `published_historical_admissions` / `published_current_fee_schedules` / `published_historical_fee_schedules` / `published_fee_components` / `published_eligibility_rules` / `published_scholarships`: each requires `publication_state = 'published'` on the child record (plus parent view membership where applicable).

---

## 4. 365-Entry Correction Manifest Evaluation (`STAGE_9D_1_CORRECTION_REVIEW_REGISTER.json`)

| `approval_status` | `proposed_action` | Entity Types | Count | Blocks Publication? |
| :--- | :--- | :--- | :---: | :--- |
| `DEFERRED` | `RETAIN` (`203`), `HISTORICAL_ONLY` (`1`) | `program_accreditation` (`194`), `campus` (`7`), `admission_cycle` (`2`), `fee_schedule` (`1`) | **204** | No (non-mutating retention) |
| `NEEDS_MORE_EVIDENCE` | `FLAG_FOR_REVIEW` (`130`), `BLOCKED_BY_MISSING_EVIDENCE` (`4`) | `program_accreditation` (`120`), `campus` (`9`), `admission_cycle` (`3`), `fee_schedule` (`1`), `institution` (`1`) | **134** | Yes for the `4` `BLOCKED_BY_MISSING_EVIDENCE` items and flagged campuses/cycles on the 5 Stage 9C.2 audit institutions |
| `PENDING` | `ADD_CANDIDATE` (`24`), `UPDATE_CANDIDATE` (`3`) | `fee_schedule` (`24` AKU), `admission_cycle` (`3`: KIU, NUST, UET Lahore) | **27** | Yes — explicit human approval required before publishing those institutions |
| `APPROVED` | — | — | **0** | — |

**Key Mapping Finding:** All `365` correction entries map to just **5** institutions (`Aga Khan University`, `Karakurum International University`, `NUST`, `UET Lahore`, `University of Balochistan`). The remaining **14** deep-researched institutions with full child data (`programs`, `accreditations`, `admission_cycles`, `fee_schedules`, `scholarships`) have **0** pending or blocked correction entries.

---

## 5. Institution Eligibility Breakdown (`STAGE_15_1_INSTITUTION_ELIGIBILITY_MATRIX.csv`)

- **Total Institutions:** `285`
- **Eligible for Formal Review Submission (`passes_view_base_gates = True`, `detail_source_url` present, `recognition_status = 'recognized'`, `PENDING = 0`):** **263**
  - **Tier A (Deep-Researched, 0 Corrections, Full Child Data):** **14** institutions (ready for immediate formal pilot review submission).
  - **Tier B (Deep-Researched, 0 Corrections, Missing Admissions/Fees/Scholarships):** **1** institution (`Mehran University of Engineering & Technology` — `80` programs, `57` accreditations, `0` admissions/fees/scholarships).
  - **Tier C (Stage 1 HEC Directory-Only):** **248** institutions (`0` programs, `synthesized_main_campus_placeholder`; would appear as directory-only profiles if submitted without Stage 3 enrichment).
- **Blocked / Awaiting Evidence or Correction Approval:** **22**
  - **18** fail base institution gates (`13` `needs_review` / `unverified`, `5` `suspended` / `needs_review`).
  - **4** pass base gates but have `PENDING` Stage 9C.2 correction candidates (`AKU`: `24` pending, `KIU`: `1` pending, `NUST`: `1` pending, `UET Lahore`: `1` pending). Note: `UoB` has `0` `PENDING` items but `29` `NEEDS_MORE_EVIDENCE` items including `0` fee schedules (`HOLD`).
- **Awaiting Second-Person Approval (`submitted`):** **0**
