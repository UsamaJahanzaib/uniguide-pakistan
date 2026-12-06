# Stage 9C.2.1 — Independent Evidence & Integrity Verification (`STAGE_9C_2_1_INDEPENDENT_VERIFICATION.md`)

**Verification Baseline:** `2026-12-03`  
**Mode:** Strict Read-Only Audit (zero edits to code, DB, migrations, CSVs, manifest, or Stage 9C.2 reports)  
**Machine-Readable Results:** [STAGE_9C_2_1_VERIFICATION_RESULTS.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/exports/STAGE_9C_2_1_VERIFICATION_RESULTS.json)

---

## 1. Workstream Verdicts

| Workstream | Verdict | Key Independent Findings |
| --- | --- | --- |
| **1. Correction Manifest (`365` entries)** | **PASS** | Unique `correction_id`s (`365/365`), `0` duplicate `(entity_type, entity_id, field_name)` triples, `0` missing provenance fields, `0` invalid DB `entity_id` references. Totals verified: `ADD_CANDIDATE: 24`, `UPDATE_CANDIDATE: 3`, `RETAIN: 203`, `FLAG_FOR_REVIEW: 130`, `BLOCKED_BY_MISSING_EVIDENCE: 4`, `HISTORICAL_ONLY: 1`. Zero mutations executed. |
| **2. Database Preservation (`uniguide_test_6b`)** | **PASS** | Database `uniguide_test_6b` at `0005_stage9b_app_role`; all `17` tables total `30,404` rows; `285` `draft` institutions; `0` rows in all `12` `published_*` views; `change_log: 1,368`; `audit_events: 48`. Exact PK & SHA-256 row-value hash match across all `5` pilot institutions (`institutions`, `campuses`, `admission_cycles`). **Limitation:** `stage9c_db_snapshot.json` covered full row payloads for the `5` pilot institutions (and `12`-row fee sample), not the other `280` institutions. |
| **3. 314 Accreditation Records** | **PASS** | Independent SQL query returned `314` `program_accreditations` rows matching the manifest `entity_id` set 100% (`exact_id_set_match: true`); coverage = `314 / 10,788` (`2.91%`); `10,474` (`97.09%`) explicitly marked unaudited; `0` misclassified `undated` records (`misclassified_undated: []`). |
| **4. AKU Fee Corrections (`26` entries)** | **PASS WITH CONDITIONS** | All `26` entries match the `12` inspected PDFs (`Page 1 of 1`) and `20` DB schedules, separate `PKR` vs `USD`, preserve `MEd` `2023-24 (Stale)` as `HISTORICAL_ONLY`, keep `2027-2028**` provisional, and block `PhD-HS` `2027-2028` `"To be updated"`. **Condition:** `ADD_CANDIDATE` entries (`24`) are schedule-level summaries rather than itemized per-component numeric JSON rows; Stage 9D must expand them from [STAGE_9C_1_AKU_FEE_PDF_CONTENT_AUDIT.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_9C_1_AKU_FEE_PDF_CONTENT_AUDIT.md) before DB insertion. |
| **5. Campus (`16`) & Admission (`8`) Decisions** | **PASS** | `0` `unverified` main campuses promoted (`bad_campus_promotions: []`); `NUST Quetta` and `UoB Kharan` retained `restricted`; KIU `03–08 Dec 2026` classified as 1st Merit List SCET fee submission; NUST PhD (`27 Nov 2026`) and UET ADP (`30 Nov 2026`) scoped to `closed` while UET BS/MS (`21 Dec 2026`) retained `open`. |

---

## 2. Acceptance & Stage 9D Readiness Recommendation

- **Is Stage 9C.2 safe to accept?** **YES (PASS WITH CONDITIONS)** — All `365` manifest entries are traceable, non-destructive, and consistent with `uniguide_test_6b`.
- **Are Stage 9D prerequisites satisfied?** **YES** — Provided Stage 9D:
  1. Applies only the `3` `UPDATE_CANDIDATE` admission fixes (`KIU Fall 2026`, `NUST PhD Spring 2027`, `UET ADP Fall 2026`) and itemized AKU `ADD_CANDIDATE` fee components via the two-person administrative workflow.
  2. Resolves or explicitly caveats `FLAG_FOR_REVIEW` items (`5` `main_campus` rows, `KIU Hunza`, `UET KSK/Rachna`, `UoB Mastung`, `AKU 2026-12-01`).
  3. Keeps `University of Balochistan` on **HOLD** (`0` published records).

Stopping here for human review.
