# Stage 9C.2 — Accreditation Coverage & Corrections (`STAGE_9C_2_ACCREDITATION_COVERAGE_AND_CORRECTIONS.md`)

**Verification Baseline:** `2026-12-03`  
**Total Imported `program_accreditations` in `uniguide_test_6b`:** `10,788`  
**Audited in Stage 9C.1 / 9C.2:** **`314`** (`2.91%` of `10,788`; exact `record_id`s exported in [STAGE_9C_2_PROPOSED_CORRECTIONS.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/exports/STAGE_9C_2_PROPOSED_CORRECTIONS.json))  
**Remaining Unaudited Records (Outside 5-Pilot Scope):** **`10,474`** (`97.09%`) — not claimed validated.

---

## 1. Selection Criteria & Coverage Matrix (`314` Audited Records)

- **Selection Criteria:** All `program_accreditations` rows where `matched_institution_id` belongs to the `5` pilot universities (`AKU: 12`, `KIU: 30`, `NUST: 97`, `UET Lahore: 141`, `UoB: 34`).

| Regulator | Pilot Institutions Covered | Total Audited | `RETAIN` (`batch_bound` / `year_end` accredited or `not_accredited`) | `FLAG_FOR_REVIEW` (`undated`, `interim`, `under_process`, `compliant_listed`, `conditional`, `needs_review`) | Live Portal Status (`2026-12-03`) |
| --- | --- | ---: | ---: | ---: | --- |
| **PEC** | NUST (`51`), UET (`98`), KIU (`3`) | `152` | `140` (`batch_bound`) | `12` (`undated` / `zero_or_interim_phase` / `needs_review`) | `SOURCE_UNAVAILABLE` (`HTTP 403`) |
| **NCEAC** | NUST (`18`), UET (`36`), KIU (`17`) | `71` | `41` (`year_end`) | `30` (`conditional_or_provisional` / `under_process` / `zero_or_interim_phase` / `needs_review`) | `SOURCE_UNAVAILABLE` (`HTTP 404`) |
| **PMDC** | AKU (`3`), NUST (`22`) | `25` | `0` | `25` (`undated`) | `SOURCE_UNAVAILABLE` (`SSL error`) |
| **AHPC** | AKU (`9`) | `9` | `0` | `9` (`compliant_listed` / `undated`) | Not queried |
| **NAEAC** | NUST (`3`), UET (`1`), KIU (`5`) | `9` | `5` (`batch_bound`) | `4` (`zero_or_interim_phase`) | `SOURCE_UNAVAILABLE` (`ReadTimeout`) |
| **NTC** | KIU (`2`), UET (`4`) | `6` | `5` (`batch_bound`) | `1` (`zero_or_interim_phase` / `undated`) | Not queried |
| **NACTE** | KIU (`3`) | `3` | `0` | `3` (`under_process` / `undated`) | `SOURCE_UNAVAILABLE` (`HTTP 525`) |
| **PCATP** | NUST (`1`), UET (`2`) | `3` | `0` | `3` (`undated`) | `HTTP 200` (requires manual list check) |
| **NBEAC** | NUST (`1`) | `1` | `0` | `1` (`under_process` / `year_end`) | `HTTP 200` (`2026-27` cycle open) |
| **PBC** | NUST (`1`) | `1` | `1` (`batch_bound`) | `0` | Not queried |
| **UoB (All Bodies)** | UoB (`34`: `NACTE, NBEAC, NCEAC, PBC, PCP, PMDC`) | `34` | `8` (`batch_bound` / `year_end`) | `26` (`undated` / `interim` / `under_process`) | Mixed / `SOURCE_UNAVAILABLE` |
| **Total** | **All 5 Pilot Institutions** | **`314`** | **`200`** | **`114`** | — |

- **Governance Rules Preserved:** Zero `undated` records promoted; zero `batch_bound` dates converted into inferred expiry dates; unavailable regulator sites never treated as non-accreditation.
