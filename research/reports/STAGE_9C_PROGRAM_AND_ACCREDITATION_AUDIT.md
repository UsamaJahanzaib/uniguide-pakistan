# Stage 9C — Program & Professional Accreditation Audit (`STAGE_9C_PROGRAM_AND_ACCREDITATION_AUDIT.md`)

**Verification Baseline:** `2026-12-03`

---

## 1. Academic Program Catalog Verification

| Institution | DB Programs | DB Offerings (`campus_null`) | Official Catalog / Portal Status (`2026-12-03`) | Distinction Notes |
| --- | ---: | ---: | --- | --- |
| **AKU** | `21` | `21` (`0`) | **PARTIAL** — Fee PDFs (`12`) confirm active Medical College / SONAM / FAS programs; `http://www.aku.edu/` timed out | Catalog existence separated from `2027` active intake |
| **KIU** | `101` | `101` (`0`) | **VERIFIED_CURRENT** — `admissions.kiu.edu.pk`, `hunza.kiu.edu.pk`, `kgs.kiu.edu.pk` active (`HTTP 200`) | SCET Fall 2026 merit list live; graduate rules 2026 posted |
| **NUST** | `128` | `151` (`0`) | **VERIFIED_CURRENT** — `nust.edu.pk`, `ugadmissions.nust.edu.pk`, `phdadmission.nust.edu.pk` active (`HTTP 200`) | `nio.nust.edu.pk` returned `403` |
| **UET Lahore** | `235` | `247` (`9`) | **VERIFIED_CURRENT** — `admission.uet.edu.pk/program/{1,2,3}` (`HTTP 200`) distinguishes BS (open), ADP (closed), MS (open) | `9` offerings remain `unresolved_campus` (`campus_id=NULL`) |
| **UoB** | `82` | `82` (`0`) | **PARTIAL** — `http://www.uob.edu.pk` (`HTTP 200`) lists `Prospectus BS AI 2026`, `2023`, `2022`, `2021` | HTTPS admission/program subpages timed out; cannot confirm current offering status for all `82` programs |

---

## 2. Professional Accreditation Audit (`program_accreditations`)

| Regulator | Live Portal Check (`2026-12-03`) | Stored DB Breakdown Across Pilot 5 | Audit Outcome |
| --- | --- | --- | --- |
| **NBEAC** | `https://nbeac.org.pk/` (`HTTP 200`, `2026-27` cycle open) | NUST (`1` `under_process/year_end`) | **VERIFIED_CURRENT** (portal accessible; DB status preserved) |
| **PCATP** | `https://pcatp.org.pk/` (`HTTP 200`) | NUST (`1` `accredited/undated`), UET (`2` `accredited/undated`) | **REQUIRES_MANUAL_REVIEW** (`undated` records cannot be promoted to currently accredited) |
| **PEC** | `https://www.pec.org.pk/` (**`HTTP 403`**) | NUST (`51`), UET (`98`), KIU (`3`) — mix of `batch_bound`, `undated`, `zero_or_interim_phase` | **SOURCE_UNAVAILABLE** for live re-check; existing `batch_bound` / `undated` distinctions preserved |
| **NCEAC** | `https://www.nceac.org.pk/` (**`HTTP 404`**) | NUST (`18`), UET (`36`), KIU (`17`) — `accredited`, `conditional_or_provisional`, `not_accredited`, `under_process`, `zero_or_interim_phase` | **SOURCE_UNAVAILABLE** for live re-check |
| **NAEAC** | `https://www.naeac.org/` (**`ReadTimeout`**) | NUST (`3`), UET (`1`), KIU (`5`) | **SOURCE_UNAVAILABLE** for live re-check |
| **NACTE** | `https://www.nacte.org.pk/` (**`HTTP 525`**) | KIU (`3` `under_process/undated`) | **SOURCE_UNAVAILABLE** for live re-check |
| **PMDC** | `https://www.pmdc.pk/` (**`SSL: CERTIFICATE_VERIFY_FAILED`**) | AKU (`3` `undated`), NUST (`22` `undated`) | **SOURCE_UNAVAILABLE** for live re-check; `undated` records remain non-promoted |
| **AHPC / PBC / NTC** | Not queried separately in bulk run | AKU AHPC (`9` `compliant_listed/undated`), NUST PBC (`1` `batch_bound`), KIU/UET NTC (`6`) | **REQUIRES_MANUAL_REVIEW** (never inferred from HEC recognition) |
