# Stage 9C — Pilot Candidate Decisions (`STAGE_9C_PILOT_CANDIDATE_DECISIONS.md`)

**Verification Baseline:** `2026-12-03`  
**Rule:** Fresh reassessment based strictly on `2026-12-03` evidence; no predetermined approvals.

---

## 1. Reassessed Candidate Decisions

| # | Institution | Previous Stage 9A Status | Fresh Stage 9C Recommendation | Evidence & Unresolved Gaps Driving Decision |
| --- | --- | --- | --- | --- |
| 1 | **Aga Khan University (AKU)** (`209bfe73-b7cc-5252-88a7-80f15aef6e38`) | Approved with caveats | **CONDITIONAL APPROVAL** *(downgraded from direct approval)* | **Positive:** HEC `recognized` (`2026-12-03`); `12` official `fee-structure-*.pdf` schedules verified (`HTTP 200`). **Gaps:** `key-dates/Pages/pakistan.aspx` and `financial-assistance.aspx` returned `HTTP 404`; `http://www.aku.edu/` timed out; stored `2026-12-01` deadline is now stale; all `12` accreditations (`AHPC`, `PMDC`) are `undated`. Must update stale admission status before publishing. |
| 2 | **Karakoram International University (KIU)** (`96c1b478-49e9-5d1c-ab02-abaf1b99b166`) | Approved with caveats | **CONDITIONAL APPROVAL** *(requires admission & main-campus flag sync)* | **Positive:** HEC `recognized`; `admissions.kiu.edu.pk`, `hunza.kiu.edu.pk`, `kgs.kiu.edu.pk`, `scholarships.kiu.edu.pk`, and `Fall 2026 & Spring 2027` fee structure all `HTTP 200`. **Gaps:** `Fall 2026` stored `open` cycle is now at First Merit List fee submission (`03–08 Dec 2026`); `Main Campus Gilgit` is `unverified` in `campuses`; `PEC`/`NCEAC`/`NAEAC`/`NACTE` live portals unavailable (`403`/`404`/`525`/timeout). |
| 3 | **National University of Sciences & Technology (NUST)** (`7a975345-0830-5259-abd8-9c30df63eca5`) | Conditional | **CONDITIONAL APPROVAL** | **Positive:** HEC `recognized`, `ugadmissions.nust.edu.pk` & `phdadmission.nust.edu.pk` `HTTP 200`. **Gaps:** Stored `Spring 2027` `open` (`dl=2026-11-27`) is now **closed** (`phdadmission.nust.edu.pk`); `nio.nust.edu.pk` returned `HTTP 403`; `Quetta` sub-campus remains `restricted`; `Main Campus` is `unverified` in `campuses`. |
| 4 | **University of Engineering & Technology, Lahore (UET Lahore)** (`3f29d034-a1b0-5fa5-9850-cd272f6aa462`) | Conditional | **CONDITIONAL APPROVAL** | **Positive:** HEC `recognized`; `admission.uet.edu.pk` (`BS`/`MS` open, `ADP` closed, `Spring 2027` fee schedule) and `ecat.uet.edu.pk` all `HTTP 200`. **Gaps:** Stored `Fall 2026` (`dl=2026-11-30`) is now **closed** (`ADP Applications Closed`); `9` of `247` offerings have `campus_id=NULL` (`unresolved_campus`); `Main Campus` is `unverified` in `campuses`. |
| 5 | **University of Balochistan (UoB)** (`2c1ba65d-8149-53e4-b08b-2ec5e86ae049`) | Hold | **HOLD / DO NOT PUBLISH** | **Blockers:** `0` verified fee schedules in DB and `https://www.uob.edu.pk/fee-structure/` timed out (`ConnectTimeout`); HTTPS admission pages timed out; stored `open` admission cycles lack deadlines; `Kharan` sub-campus recognition window (`14-01-2024 to 31-01-2025`) is expired/`restricted`. |
