# Stage 18 — Admissions, Fees, Scholarships & Accreditation Coverage

**Date:** 2026-12-06  
**Source:** Read-only SQL analysis of `admission_cycles`, `fee_schedules`, `fee_components`, `scholarships`, and `accreditations`/`program_accreditations` (`N = 285` institutions).

---

## 1. Category Coverage Summary (Denominator: `285` Institutions)

| Category | Institutions Covered | Missing Institutions | Total Records | Published Records |
|---|---:|---:|---:|---:|
| **Admission Cycles** | **19** (`6.7%`) | `266` (`93.3%`) | `61` (`24` open, `24` closed, `7` not_announced, `6` announced) | `0` |
| **Fee Schedules** | **18** (`6.3%`) | `267` (`93.7%`) | `793` schedules (`2,562` components) | `0` |
| **Scholarships** | **19** (`6.7%`) | `266` (`93.3%`) | `226` | `0` |
| **Accreditations** | **246** (`86.3%`) | `39` (`13.7%`) | `10,788` accreditation rows | `0` |

---

## 2. Session-Awareness & Freshness Notes
- **Admissions (`61` cycles):** Only `12 / 285` (`4.2%`) institutions currently have at least one `open` admission cycle recorded; `24` cycles are `closed`, `7` `not_announced`, and `6` `announced`.
- **Fees (`793` schedules):** `Mehran University of Engineering & Technology` and `University of Balochistan` (both in the 20-university program cohort) currently have `0` fee schedules, alongside all `265` non-cohort institutions.
- **Accreditations (`10,788` rows):** Broadest national coverage (`246 / 285` institutions), sourced from regulatory councils (PEC, NCEAC, PMDC, PCP, PVMC, PBC, NACTE, NAEAC, NBEAC, PNMC, AHPC, NCT, NTC, PCATP). Explicit risk statuses (`233` `not_accredited`, `45` `suspended_or_stopped`, `42` `expired`, `38` `fake_unrecognized`) must be preserved and surfaced transparently.

---

## 3. Required Collection & Labelling Standards
- **Never fabricate** admission dates, fee amounts, or scholarship availability for the `266–267` uncollected institutions.
- Label missing admissions/fees/scholarships explicitly as **"Not yet verified / Check official university portal"** with session-aware timestamps (`retrieved_at`, `academic_session`).
