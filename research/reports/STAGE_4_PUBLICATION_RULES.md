# Stage 4 — Independent Status & Publication Safety Rules

UniGuide enforces **8 independent status dimensions**. No status dimension may be inferred from another.

## 1. The Eight Independent Dimensions

| Dimension | Source Field(s) | Allowed Values / Semantics | Non-Inference Rule |
| :--- | :--- | :--- | :--- |
| 1. **Source Verification Status** | `verification_status` | `official_listed`, `needs_review`, `expired` | Indicates whether an official primary source was directly verified; never implies accreditation or admission openness. |
| 2. **Institutional Recognition** | `institutions.operational_status`, `institutions.institution_type` | `active`, `suspended`; `university`, `classification_pending` | An `active` HEC-listed university does **not** imply its sub-campuses or professional programs are approved. |
| 3. **Campus Recognition** | `campuses.hec_recognition_status`, `campuses.operational_status` | `recognized`, `restricted`, `suspended`, `not_applicable`; `active`, `closed`, `merged`, `upgraded`, `unknown` | `study_center` and `student_support_center` rows are `not_applicable` (never `recognized`). Closed/restricted campuses must not show active offerings. |
| 4. **Professional Accreditation** | `program_accreditations.status_normalized` | `accredited`, `conditional_or_provisional`, `zero_or_interim_phase`, `reaccreditation`, `noc_issued`, `compliant_listed`, `recognized_college`, `under_process`, `not_accredited`, `suspended_or_stopped`, `noc_declined_or_withdrawn`, `expired`, `fake_unrecognized`, `needs_review`, `unknown` | A listed council record is **not** automatically `accredited`. University recognition never implies council accreditation. |
| 5. **Qualification Recognition** | `qualifications_hec_level7_8.noc_status` | HEC Level 7–8 NOC issued/verified | Covers MS/MPhil/PhD NOCs only; absence from the Level 7–8 PDF does not invalidate BS/undergraduate degrees, nor does it represent the full PQR. |
| 6. **Operational Status** | `institutions.operational_status`, `campuses.operational_status` | `active`, `suspended`, `closed`, `merged`, `upgraded`, `unknown` | `suspended` or `closed` entities must be excluded from active student discovery. |
| 7. **Admission Status** | `admission_cycles.admission_status` | `open`, `announced`, `closed`, `not_announced` | Determined per intake cycle and date; expired cycles must be marked historical/closed rather than open. |
| 8. **Validity Period** | `batch_from`, `batch_to`, `session_start`, `session_end`, `academic_session` | Explicit batch/year/session bounds | Accreditation or fee validity for a prior batch/session must never be extrapolated to current admissions. |

## 2. Mandatory Publication Gates (Verified Against Current Datasets)

- **Blocked from Active Public Listing (Hard Suppress / Warning Banner Only):**
  - **Institutions (`5` `suspended` + `13` `needs_review`):** Including `Al-Khair University`, `Global Institute, Lahore`, `Preston Institute of Management, Science & Technology`, `Preston University, Karachi`, `Sindh Institute of Management & Technology` (all `suspended`), plus `Preston University, Kohat` (`active`, `needs_review`).
  - **Campuses (`14` `suspended`, `14` `closed`, `25` `restricted`, `51` `not_applicable`):** Must never display as HEC-recognized physical campuses.
  - **PNMC Fake Institutes (`38` rows):** `status_normalized = fake_unrecognized`, `verification_status = needs_review` (`0` marked `official_listed`). Must never appear as recognized.
  - **NAEAC Non-Accredited Programs (`54` rows):** `status_normalized = not_accredited`. Must never appear as accredited.
  - **PCP Show-Cause / Admission Stoppage / Withdrawn NOC:** Must retain `suspended_or_stopped` / `noc_declined_or_withdrawn` / `needs_review` restrictions.
  - **PVMC Not Approved:** Must retain non-approved status.
  - **Expired / Restricted Accreditations (`42` `expired`, `45` `suspended_or_stopped`, `3` `noc_declined_or_withdrawn`):** Never displayed as currently accredited.
  - **Unverified / Blocked Stage 3 Institutions:** P20 MUET (Cloudflare 403 partial gaps), P06 UoB (DNS instability), P11 UAF (expired SSL / partial fees) must carry source-limitation notices.
