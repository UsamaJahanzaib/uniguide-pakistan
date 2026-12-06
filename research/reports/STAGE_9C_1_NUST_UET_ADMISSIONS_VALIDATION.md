# Stage 9C.1 — NUST & UET Admissions Validation (`STAGE_9C_1_NUST_UET_ADMISSIONS_VALIDATION.md`)

**Verification Baseline:** `2026-12-03` (`2026-12-03T23:06:27`–`28+05:00`)

---

## 1. Exact Notice & Date Verification

| Institution & Cycle | Official URL (`HTTP 200`) | Exact Official Text Observed (`2026-12-03`) | DB Stored Value | Status on `2026-12-03` |
| --- | --- | --- | --- | --- |
| **NUST — PhD Spring 2027** | `https://phdadmission.nust.edu.pk/` | `"New registration is currently not open"`, `"Applications can be processed online ... from 25 Oct 2026. The last date for the submission of applications is 27 Nov 2026. The last date for the submission of applications Fee is 30 Nov 2026. Classes will commence from 25 January 2027 (Tentatively)."` | `2026-27: Spring 2027 = open (dl=2026-11-27)` | **CLOSED** (`VERIFIED_CONTRADICTORY` — DB `open` is stale) |
| **NUST — UG NET-2027** | `https://ugadmissions.nust.edu.pk/` | `"Result of NET-2027 (Series-1) conducted from 17 Nov to 01 Dec 2026 has been uploaded."`, `"Series-1 Application Form Last Date: 19 Nov 2026"`, `"Registration Closed"`, `"Series-2: Dec 2026 – Jan 2027"`, `"ACT/SAT Basis Admissions Fall 2027 ... will start from 20-Apr-2027"` | `Fall 2027 = closed (dl=2026-11-19)` + `announced` series | **VERIFIED_CURRENT** (`Series-1` closed; `Series-2`/`ACT-SAT` upcoming) |
| **UET Lahore — BS Spring 2027** | `https://admission.uet.edu.pk/program/1` | `"Bachelors in Sciences | BS Applications Open"` | `2026-27: Spring 2027 = open (dl=2026-12-21)` | **OPEN** (`VERIFIED_CURRENT` — scoped to BS Spring 2027) |
| **UET Lahore — MS/MPhil Spring 2027** | `https://admission.uet.edu.pk/program/3` | `"Master | MS Applications Open"`, `"Following programs are offered in MS-SPR-2027-1"` | `2026-27: Spring 2027 = open (dl=2026-12-21)` | **OPEN** (`VERIFIED_CURRENT` — scoped to MS Spring 2027) |
| **UET Lahore — ADP Fall 2026** | `https://admission.uet.edu.pk/program/2` & `/downloads` | `"ADP Applications Closed | Merit List Live | Merit List 1 is live."`, `"1st Merit List for ADP Fall 2026 ... Classes will commence from 14 December 2026"`, `"until Tuesday, November 24, 2026"` | `2026-27: Fall 2026 = open (dl=2026-11-30)` | **CLOSED** (`VERIFIED_CONTRADICTORY` — DB `open` is stale) |
