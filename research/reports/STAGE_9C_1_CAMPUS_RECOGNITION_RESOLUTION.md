# Stage 9C.1 — Campus Recognition Resolution (`STAGE_9C_1_CAMPUS_RECOGNITION_RESOLUTION.md`)

**Verification Baseline:** `2026-12-03`  
**Primary HEC Sources Inspected:**
- `https://www.hec.gov.pk/english/universities/Pages/DAIs/HEC-recognized-Campuses.aspx` (`HTTP 200`, `2026-12-03T23:03:09+05:00`)
- All 5 HEC university profile pages (`HTTP 200`, `2026-12-03T23:03:09`–`10+05:00`)

---

## 1. Campus-by-Campus Evidence Resolution (`16` Campuses)

| Institution | Campus Name (`campuses`) | Entity Type | DB `hec_recognition_status` | Exact HEC Source Evidence (`2026-12-03`) | Resolution & Action |
| --- | --- | --- | --- | --- | --- |
| **AKU** | `Aga Khan University — Main Campus` (Karachi) | `main_campus` | `unverified` | `Sindh/Aga-Khan-University.aspx`: `Campuses: Karachi`, `City: Karachi`, `Recognised University: Yes` | **VERIFIED_CONTRADICTORY** — Main campus is explicitly listed on HEC's AKU page (`Karachi`); candidate correction to `recognized` |
| **AKU** | `Institute For the Study of Muslim Civilizations, London` | `sub_campus` | `recognized` | `HEC-recognized-Campuses.aspx`: `17 Aga Khan University, Karachi \| Institute For the Study of Muslim Civilizations, London` | **VERIFIED_CURRENT** — Explicitly listed on HEC recognized campuses page |
| **KIU** | `Main Campus Gilgit` | `main_campus` | `unverified` | `Karakurum-International-University.aspx`: `Campuses: Mian Campus; Diamir; Ghizer`, `City: Gilgit`, `Recognised University: Yes` | **VERIFIED_CONTRADICTORY** — Main campus (`Mian Campus`) explicitly listed on HEC's KIU page; candidate correction to `recognized` |
| **KIU** | `Diamer (Chilas)` | `sub_campus` | `recognized` | Listed on `Karakurum-International-University.aspx` (`Diamir`) | **VERIFIED_CURRENT** |
| **KIU** | `Ghizer` | `sub_campus` | `recognized` | Listed on `Karakurum-International-University.aspx` (`Ghizer`) | **VERIFIED_CURRENT** |
| **KIU** | `Hunza` | `sub_campus` | `recognized` | **Not** listed in `Campuses: Mian Campus; Diamir; Ghizer` on HEC KIU page or `HEC-recognized-Campuses.aspx`; active on `hunza.kiu.edu.pk` | **REQUIRES_MANUAL_REVIEW** — University-operated sub-campus, but missing from HEC's `Campuses:` field |
| **NUST** | `NUST — Main Campus` (Islamabad) | `main_campus` | `unverified` | `National-University-of-Sciences--Technology.aspx`: `Campuses: Islamabad`, `"central campus located in Islamabad"`, `18 constituent institutions` | **VERIFIED_CONTRADICTORY** — Main campus (`Islamabad`) explicitly listed on HEC's NUST page; candidate correction to `recognized` |
| **NUST** | `Quetta` | `sub_campus` | `restricted` | Not listed on `HEC-recognized-Campuses.aspx` or `Campuses: Islamabad` | **VERIFIED_CURRENT (RESTRICTED)** — Retain `restricted` |
| **UET Lahore** | `Main Campus UET Lahore` | `main_campus` | `unverified` | `University-of-Engineering-and-Technology.aspx`: `City: Lahore`, `GT Road, Lahore-Pakistan`, `Recognised University: Yes` (`Campuses: Faisalabad; Narowal` lists sub-campuses) | **VERIFIED_CONTRADICTORY** — Main campus (`GT Road, Lahore`) confirmed on HEC's UET page; candidate correction to `recognized` |
| **UET Lahore** | `Faisalabad`, `Narowal` | `sub_campus` | `recognized` | Explicitly listed on `University-of-Engineering-and-Technology.aspx`: `Campuses: Faisalabad; Narowal` | **VERIFIED_CURRENT** |
| **UET Lahore** | `Kalashah Kako`, `Rachna College, Gujranwala` | `sub_campus` / `constituent` | `recognized` | Not listed in `Campuses: Faisalabad; Narowal` or `HEC-recognized-Campuses.aspx` | **REQUIRES_MANUAL_REVIEW** — Confirm HEC constituent/sub-campus listing status |
| **UoB** | `Main Campus Quetta` | `main_campus` | `unverified` | `University-of-Balochistan.aspx`: `Campuses: Mian Campus; Kharan`, `Sariab Road, Quetta`, `Recognised University: Yes` | **VERIFIED_CONTRADICTORY** — Main campus (`Mian Campus`, `Sariab Road, Quetta`) confirmed on HEC's UoB page |
| **UoB** | `Mastung` | `sub_campus` | `recognized` | Listed on `http://www.uob.edu.pk` (`Mastung Campus`), not on `University-of-Balochistan.aspx` (`Mian Campus; Kharan`) | **REQUIRES_MANUAL_REVIEW** |
| **UoB** | `Kharan (w.e.f. 14-01-2024 to 31-01-2025)` | `sub_campus` | `restricted` | Listed on `University-of-Balochistan.aspx` (`Kharan`), with expired recognition window `31-01-2025` in DB | **VERIFIED_HISTORICAL / RESTRICTED** — Retain `restricted` |
