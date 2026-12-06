# Stage 9C.2 — Campus Recognition Correction Package (`STAGE_9C_2_CAMPUS_RECOGNITION_CORRECTION_PACKAGE.md`)

**Verification Baseline:** `2026-12-03`  
**Scope:** All `16` campus records across the `5` pilot institutions  
**Governance Rule Applied:** Institution recognition and institution profile location do **not** automatically establish formal campus recognition; no `unverified` campus is promoted to `recognized`.

---

## 1. Record-by-Record Campus Register (`16` Campuses)

| Institution | Existing Campus Name | DB `hec_recognition_status` | HEC Profile / Campus-Listing Evidence (`2026-12-03`) | Evidence Outcome | Proposed Action |
| --- | --- | --- | --- | --- | --- |
| **AKU** | `Aga Khan University — Main Campus` | `unverified` | `Sindh/Aga-Khan-University.aspx`: `Campuses: Karachi`, `City: Karachi` | `REQUIRES_MANUAL_REVIEW` | `FLAG_FOR_REVIEW` |
| **AKU** | `Institute For the Study of Muslim Civilizations, London` | `recognized` | `HEC-recognized-Campuses.aspx`: Entry `17` | `VERIFIED_CURRENT` | `RETAIN` |
| **KIU** | `Main Campus Gilgit` | `unverified` | `Karakurum-International-University.aspx`: `Campuses: Mian Campus; Diamir; Ghizer` | `REQUIRES_MANUAL_REVIEW` | `FLAG_FOR_REVIEW` |
| **KIU** | `Diamer (Chilas)` | `recognized` | Listed on `Karakurum-International-University.aspx` (`Diamir`) | `VERIFIED_CURRENT` | `RETAIN` |
| **KIU** | `Ghizer` | `recognized` | Listed on `Karakurum-International-University.aspx` (`Ghizer`) | `VERIFIED_CURRENT` | `RETAIN` |
| **KIU** | `Hunza` | `recognized` | Active on `hunza.kiu.edu.pk`; absent from HEC `Campuses:` field | `REQUIRES_MANUAL_REVIEW` | `FLAG_FOR_REVIEW` |
| **NUST** | `National University of Sciences & Technology — Main Campus` | `unverified` | `National-University-of-Sciences--Technology.aspx`: `Campuses: Islamabad` | `REQUIRES_MANUAL_REVIEW` | `FLAG_FOR_REVIEW` |
| **NUST** | `Quetta` | `restricted` | Not in HEC recognized campuses table; `recognition_records` `restricted` | `VERIFIED_CURRENT` | `RETAIN` (`restricted`) |
| **UET Lahore** | `Main Campus UET Lahore` | `unverified` | `University-of-Engineering-and-Technology.aspx`: `City: Lahore` | `REQUIRES_MANUAL_REVIEW` | `FLAG_FOR_REVIEW` |
| **UET Lahore** | `Faisalabad`, `Narowal` (`2` rows) | `recognized` | Listed on `University-of-Engineering-and-Technology.aspx`: `Campuses: Faisalabad; Narowal` | `VERIFIED_CURRENT` | `RETAIN` |
| **UET Lahore** | `Kalashah Kako`, `Rachna College, Gujranwala` (`2` rows) | `recognized` | Not listed in HEC `Campuses: Faisalabad; Narowal` field | `REQUIRES_MANUAL_REVIEW` | `FLAG_FOR_REVIEW` |
| **UoB** | `Main Campus Quetta` | `unverified` | `University-of-Balochistan.aspx`: `Campuses: Mian Campus; Kharan` | `REQUIRES_MANUAL_REVIEW` | `FLAG_FOR_REVIEW` |
| **UoB** | `Mastung` | `recognized` | Listed on `http://www.uob.edu.pk`; absent from HEC `Campuses:` field | `REQUIRES_MANUAL_REVIEW` | `FLAG_FOR_REVIEW` |
| **UoB** | `Kharan (w.e.f. 14-01-2024 to 31-01-2025)` | `restricted` | Window expired `2025-01-31`; `recognition_records` `restricted` | `VERIFIED_HISTORICAL` | `RETAIN` (`restricted`) |

- **UET Lahore Unresolved Offerings:** `9` `program_offerings` with `campus_id = NULL` (`unresolved_campus`) are preserved as `NULL`.
