# Stage 1 Data Integrity and Reconciliation Audit

**Audit Date:** 27 November 2026 (`+05:00`)  
**Scope:** Independent read-only audit of all Stage 1 deliverables (no new browsing, no Stage 2 work, no website coding, and no modification of extracted source CSVs or raw evidence).  
**Final Recommendation:** **PASS WITH CONDITIONS**

---

## 1. Deliverables Inspected

All 8 Stage 1 files were inspected directly on disk:

| File | Role | Actual Row / Line Count | Integrity Status |
|---|---|---:|---|
| `research/raw/hec_institutions_raw.csv` | Raw directory + detail extracts | **285** data rows | Valid, 0 missing required fields |
| `research/normalized/institutions.csv` | Normalized institution register | **285** data rows | Valid, 285 unique `record_id` & `slug` |
| `research/raw/hec_campuses_raw.csv` | Raw campus/center table extracts | **215** data rows | Valid, 0 missing required fields |
| `research/normalized/campuses.csv` | Normalized campus/center register | **215** data rows | Valid IDs/FKs; 2 normalization conditions flagged |
| `research/conflicts/HEC_DUPLICATES_AND_CONFLICTS.csv` | Conflicts, aliases, regulatory flags | **120** data rows | Valid, 120 unique `conflict_id`, 0 duplicates |
| `research/reports/HEC_DIRECTORY_EXTRACTION.md` | Workstream A report | 147 lines | All numbers match CSVs on disk |
| `research/reports/HEC_CAMPUS_EXTRACTION.md` | Workstream B report | 111 lines | All numbers match CSVs on disk |
| `RESEARCH_CHECKLIST.csv` | Workstream status tracker | 13 lines (12 tasks) | Pre-existing unquoted comma on line 5 (`NCEAC`) |

---

## 2. Resolution of Conflict-Count Discrepancy (`HEC_DUPLICATES_AND_CONFLICTS.csv`)

### 2.1 Observed Discrepancy
The Stage 1 chat summary reported:
- `120` total conflict rows
- `71` `resolved_alias` + `50` `needs_review` (= **121**)
- `42` `high` + `4` `medium` + `75` `low` (= **121**)

### 2.2 Actual Recalculated Counts From `HEC_DUPLICATES_AND_CONFLICTS.csv`
Direct inspection of `HEC_DUPLICATES_AND_CONFLICTS.csv` confirms:
- **Total rows:** **120**
- **Unique `conflict_id` (`HEC-C001` .. `HEC-C120`):** **120**
- **Duplicate `(conflict_type, entity_a, entity_b)` tuples:** **0**
- **Repeated `entity_a` values:** **0**

**Actual `resolution_status` distribution:**
- `resolved_alias`: **71**
- `needs_review`: **49**
- **Sum:** `71 + 49 = 120`

**Actual `severity` distribution:**
- `high`: **41**
- `medium`: **4**
- `low`: **75**
- **Sum:** `41 + 4 + 75 = 120`

**Cross-tabulation (`severity × resolution_status`):**
- `low × resolved_alias`: **71** (parent-institution naming/spelling variants)
- `high × needs_review`: **41** (`17` institution regulatory restrictions/expiries + `22` campus closed/expired flags + `1` `count_discrepancy` [`HEC-C001`] + `1` `sector_and_province_conflict` [`HEC-C002`])
- `medium × needs_review`: **4** (`access_restriction_401`, `broken_navigation_link_404`, `campus_merge_conflict`, `abandoned_api_widget`)
- `low × needs_review`: **4** (`3` `url_province_mismatch` + `1` `numbering_duplicate`)

**Breakdown by `conflict_type`:**
- `name_variant_or_alias`: **71**
- `campus_status_or_expiry`: **22**
- `regulatory_restriction_or_expiry`: **17**
- `url_province_mismatch`: **3**
- `count_discrepancy`: **1**
- `sector_and_province_conflict`: **1**
- `access_restriction_401`: **1**
- `broken_navigation_link_404`: **1**
- `campus_merge_conflict`: **1**
- `numbering_duplicate`: **1**
- `abandoned_api_widget`: **1**

### 2.3 Root Cause & Correction
- **Root cause:** During Stage 1 build refinement, `#280 University of Wah` (which matched `"noc"` due to generic profile prose `"No Objection Certificates (NOCs)"`) was excluded from `regulatory_restriction_or_expiry`, reducing `HEC_DUPLICATES_AND_CONFLICTS.csv` from `121` rows (`50` `needs_review`, `42` `high`) to `120` rows (`49` `needs_review`, `41` `high`). The saved markdown reports (`HEC_DIRECTORY_EXTRACTION.md` and `HEC_CAMPUS_EXTRACTION.md`) already reflected the final `120`-row dataset (`18` `needs_review` institutions, `120` conflicts), while the Stage 1 chat summary mistakenly carried over `50 needs_review` and `42 high` alongside `N=120`.
- **Correction:** No source rows were deleted or altered. This audit formally corrects the chat-summary erratum to **`71 resolved_alias + 49 needs_review = 120`** and **`41 high + 4 medium + 75 low = 120`**.

---

## 3. Reconciliation of Campus Figures (`151` vs `96+54=150` vs `97+53=150`)

### 3.1 Recalculated Counts From `hec_campuses_raw.csv` & `campuses.csv`
Total extracted rows: **215** (`133` from Public table + `82` from Private table), spanning **77** parent institution rows (`49` Public + `28` Private).

| `entry_category_raw` | Public Table | Private Table | Combined |
|---|---:|---:|---:|
| `campus` | **97** | **53** | **150** |
| `study_center` | 15 | 0 | 15 |
| `student_support_center` | 0 | 19 | 19 |
| `upgraded_to_university` | 13 | 2 | 15 |
| `closed_or_stopped` | 7 | 7 | 14 |
| `merged` | 1 | 1 | 2 |
| **Total rows** | **133** | **82** | **215** |

### 3.2 Diagnosis: HEC Source Inconsistency + Classification Boundary (Not Missing Extraction)
1. **Confirmed HEC source self-contradiction:** On `HEC-recognized-Campuses.aspx`, the page headline states `Total No. of Campuses (Both Public and Private) = 96+55=151`, whereas Table 2's own banner on the same page states `Total: 54` (`96 + 54 = 150`).
2. **Why Public extracted `97` vs. HEC banner `96` (`+1`):** Table 1 contains `97` non-upgraded, non-closed, non-merged, non-study-center campus rows. Notably, **PUNJAB S.No 14 (`Al-Kawthar University, Karachi — Rashidabad, District Tando Allahyar`)** is misplaced inside the Public/Punjab table despite being a Private/Sindh university (`HEC-C002`). HEC likely inserted or edited rows (or excluded an entry such as `University College of Zhob` or a date-expired campus) without updating the static `Total: 96` banner. Additionally, Federal Territory reuses `S. No 4` for both NCA and Bahria University (`HEC-C009`).
3. **Why Private extracted `53` vs. HEC banner `54` (`-1`) / headline `55` (`-2`):** Table 2 contains `53` non-upgraded, non-closed, non-merged, non-SSC campus rows. **Private S.No 22 (`KIET`)** is one merged notice mentioning two former campuses (*"City Campus (Shahrah-e-Faisal (PECHS) and North Nazimabad, Karachi) merged into Main Campus"*), extracted as `1` `merged` row (`not_applicable`). Historical edits (merges, closures, and upgrades across UOL, Preston, Sarhad, IQRA, Hajvery, and KIET) were evidently made in Table 2 HTML without reconciling the `Total: 54` banner or the `96+55=151` headline.
4. **Conclusion:** Zero rows were omitted by extraction. The `97 + 53 = 150` split is preserved transparently without forcing totals to match HEC's contradictory `151` headline or `96 + 54` banners.

---

## 4. Verification of All Status Distributions & Combinations

### 4.1 `institutions.csv` (N = 285)
- **`sector`:** `public` **165**, `private` **120** (`165 + 120 = 285`)
- **`institution_type`:** `university` **226**, `classification_pending` **59** (`226 + 59 = 285`)
- **`operational_status`:** `active` **280**, `suspended` **5** (`280 + 5 = 285`)
- **`verification_status`:** `official_listed` **267**, `needs_review` **18** (`267 + 18 = 285`)

Cross-tabulation (`institution_type × operational_status × verification_status`):

| `institution_type` | `operational_status` | `verification_status` | Count |
|---|---|---|---:|
| `university` | `active` | `official_listed` | 216 |
| `classification_pending` | `active` | `official_listed` | 51 |
| `university` | `active` | `needs_review` | 8 |
| `classification_pending` | `active` | `needs_review` | 5 |
| `classification_pending` | `suspended` | `needs_review` | 3 |
| `university` | `suspended` | `needs_review` | 2 |
| **Total** | | | **285** |

**Status Combination Caution Found (`institutions.csv`):**
- **No `suspended` institution is `official_listed` (good):** all `5` suspended entries are `needs_review`.
- **Caution on `active` + `needs_review` (13 rows):** 12 institutions carry active directory status alongside HEC detail-page restrictions, provisional NOCs (e.g., 2017/2020), or expired intake windows (e.g., 2021/2024), plus 1 institution (`#211 SIPMR`) whose detail page returned `401`. Any downstream filter checking `operational_status == 'active'` **must also require `verification_status != 'needs_review'`** (or surface the exact warning) before treating the institution as unrestricted.

### 4.2 `campuses.csv` (N = 215)
- **`campus_type`:** `sub_campus` **180**, `other` **19**, `study_center` **15**, `constituent` **1** (`180 + 19 + 15 + 1 = 215`)
- **`hec_entry_category`:** `campus` **150**, `student_support_center` **19**, `study_center` **15**, `upgraded_to_university` **15**, `closed_or_stopped` **14**, `merged` **2**
- **`hec_recognition_status`:** `recognized` **159**, `restricted` **25**, `not_applicable` **17**, `suspended` **14**
- **`operational_status`:** `active` **176**, `upgraded` **15**, `closed` **14**, `unknown` **8**, `merged` **2**
- **`verification_status`:** `official_listed` **159**, `needs_review` **48**, `expired` **8**

Cross-tabulation (`hec_entry_category × hec_recognition_status × operational_status × verification_status`):

| `hec_entry_category` | `hec_recognition_status` | `operational_status` | `verification_status` | Count |
|---|---|---|---|---:|
| `campus` | `recognized` | `active` | `official_listed` | **125** |
| `campus` | `restricted` | `active` | `needs_review` | **17** |
| `campus` | `restricted` | `unknown` | `expired` | **8** |
| `closed_or_stopped` | `suspended` | `closed` | `needs_review` | **14** |
| `upgraded_to_university` | `not_applicable` | `upgraded` | `needs_review` | **15** |
| `merged` | `not_applicable` | `merged` | `needs_review` | **2** |
| `student_support_center` | `recognized` | `active` | `official_listed` | **19** |
| `study_center` | `recognized` | `active` | `official_listed` | **15** |
| **Total** | | | | **215** |

**Contradictory / Risky Status Combinations Found (`campuses.csv`):**
1. **CRITICAL — `study_center` (15) & `student_support_center` (19) tagged `hec_recognition_status = 'recognized'`:**  
   Although `campus_type` (`study_center`, `other`) and `hec_entry_category` (`study_center`, `student_support_center`) preserve the distinction, setting `hec_recognition_status = 'recognized'` on these **34** non-campus entries creates an immediate risk that a downstream query filtering `hec_recognition_status == 'recognized'` returns **159** instead of **125** true un-restricted campuses—violating `PROJECT_PROPOSAL.md` §7.3 ("Treating all affiliated colleges or study centers as HEC-recognized campuses"). **Mandatory Stage 4 remediation:** re-map these 34 entries or enforce a compound gate (`hec_entry_category == 'campus' AND hec_recognition_status == 'recognized'`).
2. **HIGH — Parent Sector Conflict (`Al-Kawthar University, Karachi`):**  
   `institutions.csv` records `sector = private`, `province_territory = Sindh`, while `hec_campuses_raw.csv` reflects HEC placing it under `Public` / `PUNJAB` (`S.No 14`) for `Rashidabad, District Tando Allahyar` (`Sindh`).
3. **Cross-check Passed — No `official_listed` campus sits under a `suspended` or `needs_review` parent institution:** Verified `0` violations across all `215` rows.

---

## 5. Technical & Relational Integrity Recheck

| Check | Result | Findings / Notes |
|---|---|---|
| Raw vs. normalized row parity | **PASS** | `hec_institutions_raw` (285) == `institutions` (285); `hec_campuses_raw` (215) == `campuses` (215) |
| Unique institution `record_id` & `slug` | **PASS** | `285` unique UUIDs, `285` unique slugs |
| Unique institution names (`official_name_as_published`, `canonical_name`) | **PASS** | `285` unique case-insensitive values for both |
| Unique campus `record_id` | **PASS** | `215` unique UUIDs |
| Foreign-key integrity (`campuses.parent_institution_id` -> `institutions.record_id`) | **PASS** | `215 / 215` (`100%`) valid; `77 / 77` parent rows verified against HEC directory |
| Required fields populated (no blank critical provenance/keys) | **PASS** | `0` empty required fields across all 5 CSVs (`source_url`, `retrieved_at`, `verification_status` 100% populated) |
| Duplicate `official_website_url` | **FLAGGED** | `283` unique URLs across `284` non-empty entries: `#164 Preston University, Karachi` (`suspended`) and `#165 Preston University, Kohat` (`active`/`needs_review`) share `http://www.preston.edu.pk` |
| Unique `(parent_institution_id, official_name)` in `campuses.csv` | **PASS** | `0` duplicates |
| Unique `(parent_institution_id, normalized_name)` in `campuses.csv` | **FAIL / CONDITION** | **8 colliding `(parent_institution_id, normalized_name)` keys** covering **20 rows** because `normalized_name` formatted `<Parent> — <City>`, collapsing distinct campuses/SSCs in the same city (`Iqra — Karachi` ×5, `Iqra — Islamabad` ×2, `Sarhad — Islamabad` ×5 / `Abbottabad` ×3 / `Mardan` ×2 / `Dir Lower` ×2 / `Swat` ×2, `Univ. of Sargodha — Faisalabad` ×2 for `Faisalabad (Women)` and `Lyallpur`). Must be disambiguated before PostgreSQL `UNIQUE` index enforcement (`UNIVERSITY_DATA_SCHEMA.md` §3). |
| `RESEARCH_CHECKLIST.csv` formatting | **NOTE** | Line 5 (`NCEAC` baseline row) has an unquoted comma (`Program-specific, capture batch/session`) producing 7 CSV fields instead of 6. |

---

## 6. Explicit Publication Restrictions & Records Requiring Human Review

**No record in Stage 1 should be displayed as "HEC verified for current session" yet** (all clean records are at most `official_listed` pending review). Specifically, the following records **MUST NOT** be displayed as currently/unconditionally recognized without human review and explicit caveat/blocking:

### 6.1 Institutions Blocked or Restricted From Unconditional Display (72 Distinct Institutions)
1. **Suspended / Admissions Stopped or Banned (`5` institutions — BLOCK public "recognized/active" listing; display only with prominent HEC suspension/ban warning):**
   - `#13` **Al-Khair University** (`university`, `suspended`) — Admissions at all levels stopped w.e.f. May 20, 2016 till date.
   - `#54` **Global Institute, Lahore** (`classification_pending`, `suspended`) — HEC-NOC SUSPENDED; admissions stopped from Fall 2016.
   - `#163` **Preston Institute of Management, Science & Technology** (`classification_pending`, `suspended`) — Admissions banned w.e.f. June 10, 2017 till date.
   - `#164` **Preston University, Karachi** (`classification_pending`, `suspended`) — Admissions banned w.e.f. October 05, 2016.
   - `#195` **Sindh Institute of Management & Technology** (`classification_pending`, `suspended`) — Admissions stopped from April 01, 2026.

2. **Active Directory Listing with Provisional / Expired / Scope-Limited HEC Notes or Unreachable Detail Page (`13` institutions — REQUIRE human review & explicit scope caveat):**
   - `#26` **Benazir Bhutto Shaheed University of Technology & Skill Development, Khairpur Mirs** (provisional NOC up to June 2017)
   - `#40` **Emaan Institute of Management & Sciences, Karachi** (allowed undergraduate programs/dates list only)
   - `#43` **Fatima Jinnah Medical University, Lahore** (NOC note scoped to MBBS and BDS)
   - `#71` **Hyderabad Institute for Technology & Management Sciences** (admissions allowed only in BS CS & BS SE up to Fall 2024)
   - `#79` **Institute for Art and Culture** (listed programs allowed up to 31 Dec 2026)
   - `#97` **Karachi Institute of Technology and Entrepreneurship (KITE), Karachi** (Architecture only, 08-03-2021 to 31-12-2021 — expired note)
   - `#119` **Metropolitan University Karachi** (High Court Sindh WP 2753/2023 intake/program cap)
   - `#165` **Preston University, Kohat** (admissions allowed only at Kohat main seat & Islamabad campus)
   - `#173` **Rawalpindi Medical University** (provisional NOC up to Dec 2020)
   - `#204` **Thal University, Bhakkar** (listed UG departments up to June 2024 — expired note)
   - `#210` **The Shaikh Ayaz University, Shikarpur Sindh** (UG intake allowed till 31 Dec 2024 — expired note)
   - `#211` **The Sindh Institute of Physical Medicine and Rehabilitation, Karachi** (`SIPMR.aspx` returned HTTP `401 UNAUTHORIZED`)
   - `#252` **University of Lakki Marwat** (on-campus admissions allowed w.e.f. June 1, 2024 following 2022–2024 ban)

3. **Unclassified Entity Type (`59` `classification_pending` institutions — `51` `official_listed` + `8` overlapping with lists 1–2 above):**
   - Must not be labeled `"University"` without statutory charter verification (`University` vs. `DAI` vs. `Chartered College/Institute`).

### 6.2 Campus Entries Blocked or Restricted From Unconditional "Recognized Campus" Display (90 of 215 Rows)
Only **`125`** rows (`campus + recognized + active + official_listed`) qualify as clean `official_listed` campuses. The remaining **`90`** rows **MUST NOT** be presented as currently recognized sub-campuses:
- **`14` `closed_or_stopped` (`suspended`)** — UoG (`Lahore`, `Mandi Bahauddin`), UoS (`Lahore`, `Mandi Bahauddin`, `Gujranwala`, `Faisalabad (Women)`, `Lyallpur`), Preston Kohat (`Peshawar`, `Lahore`), Sarhad (`Ras-Al-Khaimah UAE`, `Mardan`), IQRA (`Quetta`, `Karachi Bahria Town`), Hajvery (`Sheikhupura`).
- **`8` `expired` (`restricted`, end date prior to `2026-11-27`)** — UoS Swat (`Women Campus Swat` to `30-09-2025`), UoB Quetta (`Kharan` to `31-01-2025`), Hamdard (`Islamabad` to `31-12-2024` / `Spring-2025`), Riphah (`Malakand` to `Fall 2024`, `Islamabad Gulberg Greens` to `31-12-2024`), Ibadat (`Pakpattan` to `31-12-2024`), DHA Suffa (`DHA City-Karachi` to `31-12-2025`), Indus (`North Campus-Karachi` to `Fall 2025`).
- **`17` `restricted` + `needs_review` (program-limited, date-bound, or conflicting)** — NUST (`Quetta`), GCU Faisalabad (`Chiniot`, `Hafizabad` expiring `31-12-2026`), PMAS Arid (`Attock`), **Al-Kawthar (`Rashidabad, District Tando Allahyar` — sector/province conflict `HEC-C002`)**, Sukkur IBA (`Khairpur`), Preston Kohat (`Islamabad`), IQRA (`North Campus`, `Malir`, `M-9`, `Hyderabad`), FAST (`Multan`), Riphah (`Sahiwal`, `Peshawar` expiring `31-12-2026`, `Gujranwala` expiring `31-12-2026`), IUHSET (`Sialkot` expiring `31-12-2026`), Lahore Leads (`Islamabad Sub Campus`).
- **`15` `upgraded_to_university` (`not_applicable`)** — Historical provenance only; now independent universities.
- **`2` `merged` (`not_applicable`)** — LCWU `Jhang` (merged into Univ. of Jhang) and KIET `City Campus / North Nazimabad` (merged into Main Campus).
- **`15` `study_center` (Virtual University)** & **`19` `student_support_center` (Sarhad University)** — Must NEVER be displayed as recognized sub-campuses (distance-education centers only; `hec_recognition_status` must be remediated before Stage 4 DB import).

---

## 7. Audit Verdict

**Recommendation: `PASS WITH CONDITIONS`**

Stage 1 extraction is structurally complete, lossless, and accurately reconciled against live HEC pages without fabricating or forcing totals. Stage 2 may proceed **on condition** that the following remediation items remain tracked in the Stage 4 Data Readiness Gate before any database seeding or UI exposure:
1. Re-scope `hec_recognition_status` on the `34` `study_center` / `student_support_center` rows (or enforce compound status checks) so they cannot be queried as recognized campuses.
2. Disambiguate the `8` colliding `(parent_institution_id, normalized_name)` campus keys (`20` rows) prior to PostgreSQL unique-constraint enforcement.
3. Enforce publication exclusion/warning gates on all `18` `needs_review` institutions (`5` suspended, `13` restricted/provisional/401), `59` `classification_pending` institutions, and `90` non-unrestricted campus/center/historical rows.
4. Resolve `HEC-C002` (`Al-Kawthar University` sector/province conflict) and verify the `8` expired campus notices and `401`/`404` HEC endpoints (`SIPMR.aspx`, `Illegal-DAIs.aspx`) during human/Stage 2 review.
