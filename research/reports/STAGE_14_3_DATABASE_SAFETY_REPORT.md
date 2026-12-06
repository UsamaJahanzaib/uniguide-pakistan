# Stage 14.3 — Database Safety Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Target Database:** `uniguide_test_6b` (`127.0.0.1:55432`)  
**Status:** **VERIFIED SAFE (Pre-Integration and Post-Integration Identical)**

---

## 1. Isolation, Migration Parity & Governance Checks

- **Database Target:** `uniguide_test_6b`
- **Alembic Version:** `0005_stage9b_app_role`
- **Institutions Publication State:** `[('draft', 285)]` — all 285 institutions remained `draft` before and after Stage 14.3.
- **Published Views (12/12):** Every `published_*` view returned `0` rows before and after integration:
  `published_accreditations=0`, `published_campuses=0`, `published_current_admissions=0`, `published_current_fee_schedules=0`, `published_eligibility_rules=0`, `published_fee_components=0`, `published_historical_admissions=0`, `published_historical_fee_schedules=0`, `published_institutions=0`, `published_program_offerings=0`, `published_programs=0`, `published_scholarships=0`.
- **Audit & Change Tracking:** `change_log: 1368`, `audit_events: 68` (unchanged pre/post).

## 2. Full Table Row Counts (24 Tables, Total `30,486` Rows)

- `accreditation_bodies`: `16` | `admission_cycles`: `61` | `audit_events`: `68` | `campuses`: `500`
- `change_log`: `1368` | `departments`: `726` | `disciplines`: `0` | `eligibility_rules`: `182`
- `entity_revisions`: `0` | `fact_verifications`: `285` | `fee_components`: `2562` | `fee_schedules`: `793`
- `institution_affiliations`: `0` | `institution_aliases`: `0` | `institutions`: `285` | `program_accreditations`: `10788`
- `program_offerings`: `3152` | `programs`: `2621` | `qualifications`: `4734` | `recognition_records`: `500`
- `scholarships`: `226` | `sources`: `1605` | `user_sessions`: `0` | `users`: `14`
