# Stage 9A — Institution Dependency Audit (`STAGE_9A_INSTITUTION_DEPENDENCY_AUDIT.md`)

**Date:** 2026-12-02  
**Target Database:** `uniguide_test_6b` (read-only audit; `0` records modified or published)

---

## 1. Proposed Pilot Institutions (5 Selected)

Selected across diverse provinces/territories, sectors, institutional profiles, and completeness levels (not cherry-picking only the most complete records):
1. **National University of Sciences & Technology (NUST)** — `7a975345-0830-5259-abd8-9c30df63eca5` (ICT, Public)
2. **Aga Khan University (AKU)** — `209bfe73-b7cc-5252-88a7-80f15aef6e38` (Sindh, Private)
3. **University of Engineering & Technology, Lahore (UET Lahore)** — `3f29d034-a1b0-5fa5-9850-cd272f6aa462` (Punjab, Public)
4. **University of Balochistan (UoB)** — `2c1ba65d-8149-53e4-b08b-2ec5e86ae049` (Balochistan, Public)
5. **Karakurum International University (KIU)** — `96c1b478-49e9-5d1c-ab02-abaf1b99b166` (Gilgit-Baltistan, Public)

---

## 2. Dependency Matrix Across All 12 Entity Relationships

| Table / Dependency | NUST | AKU | UET Lahore | UoB | KIU |
| --- | ---: | ---: | ---: | ---: | ---: |
| `institutions` (`publication_state`) | `draft` | `draft` | `draft` | `draft` | `draft` |
| `campuses` (total / `hec_recognized`) | `2` / `0` | `2` / `1` | `5` / `4` | `3` / `1` | `4` / `3` |
| `departments` | `76` | `4` | `54` | `49` | `28` |
| `programs` | `128` | `21` | `235` | `82` | `101` |
| `program_offerings` (total / `campus_null`) | `151` / `0` | `21` / `0` | `247` / `9` | `82` / `0` | `101` / `0` |
| `eligibility_rules` (total / `offering_linked`) | `2` / `1` | `3` / `0` | `3` / `1` | `3` / `1` | `49` / `36` |
| `admission_cycles` (active+announced / closed) | `6` (`5` / `1`) | `4` (`4` / `0`) | `4` (`3` / `1`) | `3` (`2` / `1`) | `4` (`1` / `2`) |
| `fee_schedules` | `4` | `20` | `6` | **`0`** | `8` |
| `fee_components` | `16` | `13` | `13` | **`0`** | `32` |
| `scholarships` (all `is_ongoing = NULL`) | `5` | `2` | `4` | `1` | `5` |
| `program_accreditations` (expired / undated) | `97` (`16` / `33`) | `12` (`0` / `12`) | `141` (`25` / `15`) | `34` (`2` / `24`) | `30` (`7` / `6`) |
| `recognition_records` | `2` (`recognized`, `restricted`) | `2` (`recognized`) | `5` (`recognized`) | `3` (`recognized`, `restricted`) | `4` (`recognized`) |
| `fact_verifications` | `1` | `1` | `1` | `1` | `1` |
| Orphan FK checks (`prog->dept`, `off->prog`) | `0` / `0` | `0` / `0` | `0` / `0` | `0` / `0` | `0` / `0` |

---

## 3. Relationship Integrity & Identified Gaps

- **Referential Integrity (`PASS`):** `0` orphaned `programs.department_id` or `program_offerings.program_id` rows across all 5 institutions. No missing relationships were fabricated.
- **UET Lahore Unresolved Campus Offerings (`FAIL / CAVEAT`):** `9` of `247` `program_offerings` have `campus_id = NULL` (`campus_resolution_status = 'unresolved_campus'`).
- **University of Balochistan Missing Fee Data (`FAIL / BLOCKER`):** `0` `fee_schedules` and `0` `fee_components`.
- **University of Balochistan Restricted Campus (`FAIL / CAVEAT`):** `Kharan (w.e.f. 14-01-2024 to 31-01-2025)` has an expired recognition window (`31-01-2025`) and `restricted` status in `recognition_records`.
- **NUST Campus Recognition Mismatch (`CAVEAT`):** `campuses.hec_recognition_status` shows `0` `recognized` (`Quetta` sub-campus is `restricted` in `recognition_records`), and `chartered_by` is `NULL`.
- **Scholarships Availability (`PASS WITH CAVEAT`):** All `17` scholarships across the 5 institutions have `is_ongoing = NULL` (unknown), which is explicitly preserved per Stage 6D.2.
