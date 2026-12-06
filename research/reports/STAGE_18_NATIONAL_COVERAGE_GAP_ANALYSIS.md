# Stage 18 — National Coverage Gap Analysis

**Date:** 2026-12-06  
**Denominator Definition:** `N = 285` institutions in `uniguide_test_6b` (reconciled 1:1 with HEC `recognised.html`, `285` `detail_pages/`).

---

## 1. Master National Coverage Scorecard (Draft vs. Published)

| Coverage Dimension | Draft Institutions Covered (`N=285`) | Draft Share | Published (`N=285`) | Critical Gap |
|---|---:|---:|---:|---|
| **Institution Directory Shell** | 285 | 100.0% | **0 (0.0%)** | `59` `classification_pending`, `18` `needs_review`, `5` `suspended` |
| **Campus Records (`>= 1` campus)** | 285 | 100.0% | **0 (0.0%)** | `280` main campuses marked `hec_recognition_status = 'unverified'` |
| **HEC-Recognized Campus (`>= 1`)** | 59 | 20.7% | **0 (0.0%)** | `226` institutions have `0` campuses marked `recognized` |
| **Program Catalog (`>= 1` program)** | **20** | **7.0%** | **0 (0.0%)** | **`265` institutions (`93.0%`) have `0` programs** |
| **Campus Offerings (`>= 1` offering)** | **20** | **7.0%** | **0 (0.0%)** | **`265` institutions have `0` offerings**; `20` offerings `unresolved_campus` |
| **Eligibility Rules (`>= 1` rule)** | **19** | **6.7%** | **0 (0.0%)** | **`266` institutions have `0` rules**; `182 / 182` rules have `'null'::jsonb` `structured_criteria` |
| **Admission Cycles (`>= 1` cycle)** | **19** | **6.7%** | **0 (0.0%)** | **`266` institutions have `0` cycles** |
| **Fee Schedules (`>= 1` schedule)** | **18** | **6.3%** | **0 (0.0%)** | **`267` institutions have `0` fee schedules** |
| **Scholarships (`>= 1` scholarship)** | **19** | **6.7%** | **0 (0.0%)** | **`266` institutions have `0` scholarships** |
| **Accreditations (`>= 1` record)** | 246 | 86.3% | **0 (0.0%)** | `39` institutions have `0` accreditation records |

---

## 2. Prioritized Gap Remediation Matrix

| Priority | Scope | Gap Description | Required Action |
|---|---|---|---|
| **P0 (Blocker)** | All `285` institutions | `0` published records; `0` active users/admins; no `/admin` review UI | Activate governance accounts, build/enable review workflow UI, execute two-person approvals |
| **P0 (Blocker)** | `265` institutions (`93.0%`) | `0` programs and `0` campus-level offerings | Execute official `.edu.pk` program catalog collection across all active in-scope universities |
| **P0 (Blocker)** | `280` main campuses | `hec_recognition_status = 'unverified'` & `260` `operational_status = 'unknown'` | Reconcile main campus recognition status against parent HEC `official_listed` status |
| **P1 (High)** | `59` + `18` + `5` institutions | `59` `classification_pending`, `18` `needs_review`, `5` `suspended` | Resolve charter classifications (`university` vs `dai`) and verify `needs_review` / `suspended` statuses |
| **P1 (High)** | `182` existing + `266` missing | `182` `eligibility_rules` have `'null'::jsonb`; `266` institutions have `0` rules | Approve Stage 17.6 manifests and collect official eligibility rules for remaining universities |
| **P1 (High)** | `266–267` institutions | `0` admission cycles, `0` fee schedules, `0` scholarships | Collect current-session admissions, fees, and scholarships (or label explicitly as unavailable) |
| **P2 (Medium)** | `4` universities (`20` offerings) | `unresolved_campus` on `UET Lahore (9)`, `Riphah (5)`, `Punjab (4)`, `UAF (2)` | Map unresolved offerings to verified campuses |
| **P2 (Medium)** | `3,152` offerings | `catalog_status` is `NULL` for `100%` of offerings | Populate `current` / `historical` / `discontinued` status |
