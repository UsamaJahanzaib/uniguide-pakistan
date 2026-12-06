# Stage 15.2 — Five-Institution Pilot Readiness Plan (`STAGE_15_2_FIVE_INSTITUTION_PILOT_READINESS.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.2 — Pilot Validation Plan (No Submissions Executed)  
**Date:** 2026-12-05  

---

## 1. Pilot Candidates Overview

All 5 institutions below remain in `publication_state = 'draft'` (`0` submitted, `0` approved, `0` published). All 5 pass `published_institutions` base gates (`operational_status = 'active'`, `verification_status = 'official_listed'`), hold `HEC recognized` status, have `fact_verifications = official_listed` (`2026-11-27`), and have **`0` entries** in the 365-entry Stage 9D.1 correction manifest.

| # | Institution | Institution ID | Lifecycle / Verification | Recognition | Corrections (`P/NME/DEF`) | Child-Record Publication Considerations |
| :-: | :--- | :--- | :--- | :--- | :---: | :--- |
| 1 | **Quaid-i-Azam University (QAU)** | `6fcfc0cd-464a-5637-a069-263da43397ce` | `draft` / `active` / `official_listed` | `HEC recognized` | `0 / 0 / 0` | `1` documented main campus (`0` sub-campuses); `107` programs; `56` `official_listed` accreditations; `2` admission cycles (`1` announced, `1` closed); `8` fee schedules; `56` scholarships. |
| 2 | **FAST-NUCES** | `76bece51-c043-553e-b3ee-8f94108c82fe` | `draft` / `active` / `official_listed` | `HEC recognized` | `0 / 0 / 0` | `1` documented main campus + `4` `recognized` sub-campuses (`1` `restricted` sub-campus intentionally excluded by `published_campuses`); `37` programs; `110` `official_listed` accreditations; `2` admission cycles (`closed`); `3` fee schedules; `6` scholarships. |
| 3 | **COMSATS University, Islamabad** | `113b2d5c-090e-55be-a086-86c09abe309a` | `draft` / `active` / `official_listed` | `HEC recognized` | `0 / 0 / 0` | `1` documented main campus + `6` `recognized` sub-campuses; `111` programs; `187` `official_listed` accreditations (exclude `2` `needs_review` and `1` `expired` from submission); `6` `open` admission cycles; `28` fee schedules; `10` scholarships. |
| 4 | **University of Agriculture, Faisalabad (UAF)** | `498df844-afa7-53a3-88f7-97c7976e9822` | `draft` / `active` / `official_listed` | `HEC recognized` | `0 / 0 / 0` | `1` documented main campus + `3` `recognized` sub-campuses; `124` programs; `42` `official_listed` accreditations (exclude `4` `needs_review`); `2` admission cycles (`closed`); `57` fee schedules; `62` scholarships. |
| 5 | **University of Central Punjab (UCP)** | `9339d853-e25c-544e-9d9d-0d0038cf5af0` | `draft` / `active` / `official_listed` | `HEC recognized` | `0 / 0 / 0` | `1` documented main campus (`0` sub-campuses); `115` programs; `26` `official_listed` accreditations (exclude `1` `needs_review`); `2` admission cycles (`1` `closed`, `1` `not_announced`); `80` fee schedules; `8` scholarships. |

---

## 2. Workflow Preconditions & Exclusion Rules Before Submission

1. **Provision Active Two-Person Accounts:** Distinct active `researcher` and MFA-enabled `reviewer` accounts must exist before any `/submit` -> `/approve` -> `/publish` call.
2. **Selective Child Submission:** Only submit child records with `verification_status = 'official_listed'` (or valid `admission_cycles` / `scholarships`). Do **not** submit the `7` `needs_review` accreditations (`COMSATS: 2`, `UAF: 4`, `UCP: 1`), the `1` `expired` accreditation (`COMSATS`), or `FAST-NUCES`'s `1` `restricted` sub-campus.
3. **Additional Evidence Needed:** None blocking formal pilot review for the 5 institutions above; `needs_review` accreditations remain `draft` until separately verified.
