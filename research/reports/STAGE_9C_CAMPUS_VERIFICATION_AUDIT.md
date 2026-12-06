# Stage 9C — Campus Verification Audit (`STAGE_9C_CAMPUS_VERIFICATION_AUDIT.md`)

**Verification Baseline:** `2026-12-03`  
**HEC Campus Directory Checked:** `https://www.hec.gov.pk/english/universities/Pages/DAIs/HEC-recognized-Campuses.aspx` (`HTTP 200`, `2026-12-03T22:55:52+05:00`)

---

## 1. Campus-by-Campus Audit (`16` Campuses Across 5 Institutions)

| Institution | Campus Name (`record_id`) | Type | City | DB `hec_recognition_status` | `recognition_records` | Verification Outcome & Notes |
| --- | --- | --- | --- | --- | --- | --- |
| **AKU** | `Aga Khan University — Main Campus` (`...`) | `main_campus` | Karachi | **`unverified`** | Institution `recognized` | **VERIFIED_CONTRADICTORY** — Main campus row marked `unverified` in `campuses` despite recognized parent institution |
| **AKU** | `Institute For the Study of Muslim Civilizations, London` | `sub_campus` | London | `recognized` | `campus: recognized` | **REQUIRES_MANUAL_REVIEW** — Foreign jurisdiction sub-campus; confirm HEC sub-campus listing scope |
| **KIU** | `Main Campus Gilgit` | `main_campus` | Gilgit | **`unverified`** | Institution `recognized` | **VERIFIED_CONTRADICTORY** — Main campus row marked `unverified` in `campuses` |
| **KIU** | `Hunza` | `sub_campus` | Hunza | `recognized` | `campus: recognized` | **VERIFIED_CURRENT** (confirmed on `hunza.kiu.edu.pk` & HEC) |
| **KIU** | `Diamer (Chilas)` | `sub_campus` | Chilas | `recognized` | `campus: recognized` | **VERIFIED_CURRENT** |
| **KIU** | `Ghizer` | `sub_campus` | Ghizer | `recognized` | `campus: recognized` | **VERIFIED_CURRENT** |
| **NUST** | `National University of Sciences & Technology — Main Campus` | `main_campus` | Islamabad | **`unverified`** | Institution `recognized` | **VERIFIED_CONTRADICTORY** — Main campus row marked `unverified` in `campuses` |
| **NUST** | `Quetta` | `sub_campus` | Quetta | **`restricted`** | `campus: restricted` | **VERIFIED_CURRENT (RESTRICTED)** — Campus remains flagged `restricted`; must not be promoted to unrestricted |
| **UET Lahore** | `Main Campus UET Lahore` | `main_campus` | Lahore | **`unverified`** | Institution `recognized` | **VERIFIED_CONTRADICTORY** — Main campus row marked `unverified` in `campuses` |
| **UET Lahore** | `Faisalabad` | `sub_campus` | Faisalabad | `recognized` | `campus: recognized` | **VERIFIED_CURRENT** |
| **UET Lahore** | `Kalashah Kako` | `sub_campus` | Sheikhupura | `recognized` | `campus: recognized` | **VERIFIED_CURRENT** |
| **UET Lahore** | `Narowal` | `sub_campus` | Narowal | `recognized` | `campus: recognized` | **VERIFIED_CURRENT** |
| **UET Lahore** | `Rachna College, Gujranwala` | `sub_campus` | Gujranwala | `recognized` | `campus: recognized` | **VERIFIED_CURRENT** |
| **UoB** | `Main Campus Quetta` | `main_campus` | Quetta | **`unverified`** | Institution `recognized` | **VERIFIED_CONTRADICTORY** — Main campus row marked `unverified` in `campuses` |
| **UoB** | `Mastung` | `sub_campus` | Mastung | `recognized` | `campus: recognized` | **VERIFIED_CURRENT** |
| **UoB** | `Kharan (w.e.f. 14-01-2024 to 31-01-2025)` | `sub_campus` | Kharan | **`restricted`** | `campus: restricted` | **VERIFIED_HISTORICAL / RESTRICTED** — Stated validity window expired `2025-01-31`; no renewal observed |

---

## 2. Unresolved Campus Relationships

- **UET Lahore:** `9` of `247` `program_offerings` have `campus_id = NULL` (`campus_resolution_status = 'unresolved_campus'`). Preserved as `NULL` per Stage 9C rules.
- **All 5 Main Campuses:** `campuses.hec_recognition_status` is `unverified` across all 5 main campus records in the imported dataset, requiring a controlled metadata reconciliation before publication.
