# Stage 9C.2 — Admission Status Correction Package (`STAGE_9C_2_ADMISSION_CORRECTION_PACKAGE.md`)

**Verification Baseline:** `2026-12-03`  
**Manifest Entries:** `8` `admission_cycle` entries in `STAGE_9C_2_PROPOSED_CORRECTIONS.json` (`UPDATE_CANDIDATE: 3`, `RETAIN: 2`, `FLAG_FOR_REVIEW: 1`, `BLOCKED_BY_MISSING_EVIDENCE: 2`)

---

## 1. Proposed Admission Corrections

| Institution | Existing Status & Deadline | Newly Verified Event & Date (`2026-12-03`) | Official Source URL & Location | Proposed Status & Classification | Evidence Outcome | Proposed Action |
| --- | --- | --- | --- | --- | --- | --- |
| **KIU** (`Fall 2026`) | `open`, `dl=None` | Application closed `26`/`30 Nov 2026`; **First Merit List SCET fee submission `03–08 Dec 2026`** (`BS CS, SE, AI, IT, DS`) | `https://admissions.kiu.edu.pk/announcement/bs-fall-admissions-2026-school-of-computing-and-emerging-technologies-A0WRWR` (Hero banner & Schedule table) | `closed` (Merit-list fee payment, **not** open application) | `VERIFIED_CONTRADICTORY` | `UPDATE_CANDIDATE` |
| **NUST** (`Spring 2027` PhD) | `open`, `dl=2026-11-27` | `"New registration is currently not open"`, last date `27 Nov 2026` | `https://phdadmission.nust.edu.pk/` (`DATES TO REMEMBER`) | `closed` (PhD Spring 2027 only) | `VERIFIED_CONTRADICTORY` | `UPDATE_CANDIDATE` |
| **UET Lahore** (`Fall 2026` ADP) | `open`, `dl=2026-11-30` | `"ADP Applications Closed \| Merit List 1 is live"`, app deadline `24 Nov 2026` | `https://admission.uet.edu.pk/program/2` & `/downloads` | `closed` (ADP Fall 2026 only) | `VERIFIED_CONTRADICTORY` | `UPDATE_CANDIDATE` |
| **UET Lahore** (`Spring 2027` BS & MS, `2` rows) | `open`, `dl=2026-12-21` | `"BS Applications Open"`, `"MS Applications Open"` (`MS-SPR-2027-1`) | `https://admission.uet.edu.pk/program/1` & `/program/3` | `open` (BS & MS Spring 2027) | `VERIFIED_CURRENT` | `RETAIN` |
| **AKU** (`2027-28`, `dl=2026-12-01`) | `open`, `dl=2026-12-01` | Deadline passed; stored `key-dates/Pages/pakistan.aspx` returned `HTTP 404` | `https://www.aku.edu/admissions/key-dates/Pages/pakistan.aspx` | `FLAG_FOR_REVIEW` | `SOURCE_UNAVAILABLE` | `FLAG_FOR_REVIEW` |
| **UoB** (`Fall 2026` & `Spring 2027`, `2` rows) | `open`, `dl=None` | HTTPS `/admissions/` timed out; `http://cms.uob.edu.pk/ugso/` shows `FALL-2024` | `https://www.uob.edu.pk/admissions/` & `http://cms.uob.edu.pk/ugso/` | `BLOCKED_BY_MISSING_EVIDENCE` | `SOURCE_UNAVAILABLE` | `BLOCKED_BY_MISSING_EVIDENCE` |
