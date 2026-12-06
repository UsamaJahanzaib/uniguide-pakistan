# Production Readiness Audit — Database Counts & State

**Audit Date:** 2026-12-06  
**PostgreSQL Instance:** `127.0.0.1:55432` (portable `pgdata_stage5b`)  
**Databases Verified:** `uniguide_test_6b` and `uniguide_preview_dev` (all entity counts are 100% identical across both databases).

---

## 1. Core Entity & Publication State Counts

| Table / View | Total Rows | `draft` | `submitted` | `approved` | `published` |
|---|---:|---:|---:|---:|---:|
| `institutions` | **285** | 285 | 0 | 0 | **0** |
| `campuses` | **500** | 500 | 0 | 0 | **0** |
| `programs` | **2,621** | 2,621 | 0 | 0 | **0** |
| `program_offerings` | **3,152** | 3,152 | 0 | 0 | **0** |
| `eligibility_rules` | **182** | 182 | 0 | 0 | **0** |
| `published_institutions` (view) | **0** | — | — | — | **0** |

---

## 2. Detailed Breakdown by Domain

### 2.1 Institutions (`285` total)
- **By Type:** `university`: `226`, `classification_pending`: `59`
- **By Sector:** `public`: `165`, `private`: `120`
- **By Verification Status:** `official_listed`: `267`, `needs_review`: `18`
- **By Operational Status:** `active`: `280`, `suspended`: `5`

### 2.2 Campuses (`500` total)
- **By HEC Recognition Status:**
  - `unverified`: `280`
  - `recognized`: `125`
  - `not_applicable`: `51`
  - `restricted`: `25`
  - `suspended`: `19`

### 2.3 Programs (`2,621` total) & Offerings (`3,152` total)
- **Programs by Level:** `undergraduate`: `1,164`, `postgraduate`: `913`, `doctoral`: `360`, `diploma`: `82`, `certificate`: `60`, `professional`: `42`
- **Offerings by Campus Resolution Status:**
  - `verified_main_campus`: `2,386`
  - `verified_stage1_sub_campus`: `575`
  - `verified_city_site_of_main`: `157`
  - `unresolved_campus`: `20`
  - `virtual_online`: `14`
- **Offerings `catalog_status`:** `NULL` for all `3,152` rows.

### 2.4 Eligibility, Admissions, Fees, Scholarships & Accreditations
- **`eligibility_rules`:** `182` total. Direct SQL inspection confirmed `sql_null = 0`, `structured_criteria = 'null'::jsonb` (`json_null`) = `182`, and `actual_nonnull` = **`0`** (all 182 rules store JSON `null` rather than populated structured JSON criteria).
- **`admission_cycles`:** `61` total (`closed`: `24`, `open`: `24`, `not_announced`: `7`, `announced`: `6`).
- **`fee_schedules`:** `793` total; **`fee_components`:** `2,562` total.
- **`scholarships`:** `226` total.
- **`accreditations`:** `10,788` total (`accredited`: `6,414`, `compliant_listed`: `1,236`, `recognized_college`: `1,229`, `zero_or_interim_phase`: `594`, `under_process`: `555`, `not_accredited`: `233`, `conditional_or_provisional`: `164`, `noc_issued`: `139`, `needs_review`: `68`, `suspended_or_stopped`: `45`, `expired`: `42`, `fake_unrecognized`: `38`, `reaccreditation`: `25`, `unknown`: `3`, `noc_declined_or_withdrawn`: `3`).

### 2.5 Governance, Audit & Users
- **`fact_verifications`:** `285` total.
- **`audit_events`:** `68` total.
- **`users`:** `14` total — `researcher` (`is_active = false`): `7`, `reviewer` (`is_active = false`): `7`. **`0` active users and `0` `admin` users.**
