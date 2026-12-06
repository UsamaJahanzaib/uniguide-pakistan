# Stage 9C — Admissions, Fees & Scholarships Audit (`STAGE_9C_ADMISSIONS_FEES_SCHOLARSHIPS_AUDIT.md`)

**Verification Baseline:** `2026-12-03`

---

## 1. Admissions Verification (Workstream E)

| Institution | Stored DB Cycles | Live Official Evidence (`2026-12-03`) | Reconciled Status |
| --- | --- | --- | --- |
| **AKU** | `4` (`2027-28 open dl=2026-12-01`, `2027-28 open dl=2027-01-05`, `Fall 2027 open dl=2026-12-10`, `Fall 2027 announced dl=2027-01-12`) | `key-dates/Pages/pakistan.aspx` returned `HTTP 404`; `mcpk/Pages/home.aspx` has stale `May 11, 2022` banner | **Stale claim** (`2026-12-01` deadline passed) + **`SOURCE_UNAVAILABLE`** (`404`) for remaining cycles |
| **KIU** | `4` (`Fall 2026 closed dl=2026-09-10`, `closed dl=2026-11-26`, `open dl=None`, `Spring 2027 not_announced`) | `admissions.kiu.edu.pk` (`HTTP 200`): `BS Fall Admissions 2026 First Merit List SCET - 2026 | Fee Submission Window: 03 Dec 2026 to 08 Dec 2026` | **Closed** (application window ended; merit list fee submission active `2026-12-03`–`08`) |
| **NUST** | `6` (`Fall 2027 closed dl=2026-11-19`, `announced` `2027-01-31`..`2027-07-25`, **`Spring 2027 open dl=2026-11-27`**) | `phdadmission.nust.edu.pk` (`HTTP 200`): `"New registration is currently not open"`, `"last date ... is 27 Nov 2026"`; `ugadmissions.nust.edu.pk`: `NET-2027 Series-1` result uploaded `01 Dec 2026` | **Closed** for `Spring 2027` PhD (`2026-11-27` passed -> DB `open` is **Stale claim**); **Upcoming** for `NET-2027` later series |
| **UET Lahore** | `4` (`Fall 2026 closed dl=2026-07-15`, **`Fall 2026 open dl=2026-11-30`**, `Spring 2027 open dl=2026-12-21` x2) | `admission.uet.edu.pk/program/2` (`HTTP 200`): `"ADP Applications Closed"` & `"1st Merit List for ADP Fall 2026 is Live"`; `program/1` (`BS Applications Open`) & `program/3` (`MS Applications Open`) | **Closed** for ADP Fall 2026 (DB `2026-11-30` is **Stale claim**); **Currently open** for BS & MS Spring 2027 (`2026-12-21`) |
| **UoB** | `3` (`Fall 2026 closed dl=2026-08-31`, `Fall 2026 open dl=None`, `Spring 2027 open dl=None`) | `http://www.uob.edu.pk` (`HTTP 200`) shows `Prospectus BS AI 2026`; HTTPS `/Notification/Admissions.php`, `/admissions/` timed out | **Unknown / `SOURCE_UNAVAILABLE`** (`open` without deadline cannot be verified while HTTPS portal times out) |

---

## 2. Tuition & Fee Verification (Workstream F)

| Institution | DB Fee Schedules | Live Official Evidence (`2026-12-03`) | Outcome |
| --- | --- | --- | --- |
| **AKU** | `20` (`2026-27`, `2027`, plus `2023-24 (Stale)`) | `12` official `fee-structure-*.pdf` documents returned `HTTP 200` | **VERIFIED_CURRENT** (for `2026-27`/`2027`) + **VERIFIED_HISTORICAL** (`2023-24 (Stale)` kept separate) |
| **KIU** | `8` (`Fall 2026 & Spring 2027`, plus `Spring & Fall 2025 (Stale)`) | `https://www.kiu.edu.pk/page/fee-structrue` (`HTTP 200`): `"Approved Fee Structure for Academic Semesters Fall 2026 and Spring 2027"` | **VERIFIED_CURRENT** (`Fall 2026 & Spring 2027`) + **VERIFIED_HISTORICAL** (`2025 (Stale)` kept separate) |
| **NUST** | `4` (`2026-27` PKR, `2025-26` USD) | `nust.edu.pk` (`HTTP 200`); `nio.nust.edu.pk` (`403`) | **VERIFIED_CURRENT** (national `2026-27` PKR); **`SOURCE_UNAVAILABLE`** (`403`) for international USD portal |
| **UET Lahore** | `6` (`2026-27`, `Fall 2026`) | `admission.uet.edu.pk/program/1` (`HTTP 200`): `"Undergraduate Fee Schedule for Session Spring 2027"`; `program/2` (`ADP Fee Schedule`) | **VERIFIED_CURRENT** (`Spring 2027` & `Fall 2026` schedules accessible) |
| **UoB** | **`0`** | `https://www.uob.edu.pk/fee-structure/` timed out (`ConnectTimeout`); `http://www.uob.edu.pk` has no direct fee schedule table | **`SOURCE_UNAVAILABLE`** — Official fee schedule remains unverified (`0` DB records preserved; no estimates fabricated) |

---

## 3. Scholarships Verification (Workstream G)

- Across all 5 institutions (`AKU: 2`, `KIU: 5`, `NUST: 5`, `UET Lahore: 4`, `UoB: 1`; total `17` records), **all `17` records have `is_ongoing = NULL`**.
- Live checks on `2026-12-03`:
  - `scholarships.kiu.edu.pk` (`HTTP 200`) and `uet.edu.pk/.../placement-bureau/` (`HTTP 200`, lists `1st JANUARY – JULY 2025` link) do not establish current 2026–2027 open deadlines for all stored schemes.
  - `aku.edu/.../financial-assistance.aspx` returned `HTTP 404`; `nio.nust.edu.pk/scholarship-for-international-students/` returned `HTTP 403`.
- **Outcome:** Preserve `is_ongoing = NULL` and availability as **unknown** (`VERIFY_SCHOLARSHIP_DEADLINE`) across all `17` records.
