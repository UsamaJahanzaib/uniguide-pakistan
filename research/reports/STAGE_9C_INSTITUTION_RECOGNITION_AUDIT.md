# Stage 9C — Institution Recognition Audit (`STAGE_9C_INSTITUTION_RECOGNITION_AUDIT.md`)

**Verification Baseline:** `2026-12-03` (`2026-12-03T22:55:52`–`53+05:00`)  
**Rule:** Institutional HEC recognition is kept strictly separate from campus-level recognition and professional program accreditation.

---

## 1. Five-Institution HEC Recognition Summary

| Institution (`record_id`) | Sector / Province | HEC Listing Status | Official HEC Source URL | Verification Outcome | Notes & Qualifications |
| --- | --- | --- | --- | --- | --- |
| **Aga Khan University** (`209bfe73-b7cc-5252-88a7-80f15aef6e38`) | Private / Sindh | `recognized` (`official_listed`) | `https://www.hec.gov.pk/english/universities/Pages/Sindh/Aga-Khan-University.aspx` (`HTTP 200`) | **VERIFIED_CURRENT** | `chartered_by` is `NULL` in DB (`REQUIRES_MANUAL_REVIEW` for charter authority field) |
| **Karakurum International University** (`96c1b478-49e9-5d1c-ab02-abaf1b99b166`) | Public / Gilgit-Baltistan | `recognized` (`official_listed`) | `https://www.hec.gov.pk/english/universities/Pages/Gilgit%20Baltistan/Karakurum-International-University.aspx` (`HTTP 200`) | **VERIFIED_CURRENT** | HEC spells `"Karakurum"` while university site spells `"Karakoram"`; both preserved |
| **National University of Sciences & Technology** (`7a975345-0830-5259-abd8-9c30df63eca5`) | Public / ICT | `recognized` (`official_listed`) | `https://www.hec.gov.pk/english/universities/Pages/Islamabad/National-University-of-Sciences--Technology.aspx` (`HTTP 200`) | **VERIFIED_CURRENT** | Institutional recognition does **not** validate Quetta campus (`restricted`) |
| **University of Engineering & Technology, Lahore** (`3f29d034-a1b0-5fa5-9850-cd272f6aa462`) | Public / Punjab | `recognized` (`official_listed`) | `https://www.hec.gov.pk/english/universities/Pages/Punjab/University-of-Engineering-and-Technology.aspx` (`HTTP 200`) | **VERIFIED_CURRENT** | Institutional recognition verified; `chartered_by` is `NULL` in DB |
| **University of Balochistan** (`2c1ba65d-8149-53e4-b08b-2ec5e86ae049`) | Public / Balochistan | `recognized` (`official_listed`) | `https://www.hec.gov.pk/english/universities/Pages/Balochistan/University-of-Balochistan.aspx` (`HTTP 200`) | **VERIFIED_CURRENT** | Institutional recognition does **not** validate `Kharan` sub-campus (`restricted` / expired window) |

---

## 2. Key Governance Finding

- All five institutions remain **officially listed** on HEC's recognized universities directory (`https://www.hec.gov.pk/english/universities/Pages/recognised.aspx`, `HTTP 200` on `2026-12-03`).
- `chartered_by` is `NULL` in `institutions` for all five pilot records and requires manual charter extraction if displayed to students.
