# Stage 6D.1 — Final Dataset Reconciliation Report

**Audit Mode:** Strictly Read-Only (`research/staging/data/` vs `STAGE_5B_VALIDATION_RESULTS.json`)  
**Reference Date:** `2026-12-02`

---

## 1. Resolution of the 1,000-Record Discrepancy (`30,404` vs. `31,404`)

**Corrected Total Record Count:** **`30,404`**

| # | Table | Stage 5B Count | Current CSV Count | Diff | Source File Changed? | Explanation |
| ---: | :--- | ---: | ---: | ---: | :---: | :--- |
| 1 | `sources` | 1,605 | 1,605 | 0 | No | Exact match |
| 2 | `accreditation_bodies` | 16 | 16 | 0 | No | Exact match |
| 3 | `institutions` | 285 | 285 | 0 | No | Exact match |
| 4 | `campuses` | 500 | 500 | 0 | No | Exact match |
| 5 | `departments` | 726 | 726 | 0 | No | Exact match |
| 6 | `programs` | 2,621 | 2,621 | 0 | No | Exact match |
| 7 | `program_offerings` | 3,152 | 3,152 | 0 | No | Exact match |
| 8 | `eligibility_rules` | 182 | 182 | 0 | No | Exact match |
| 9 | `admission_cycles` | 61 | 61 | 0 | No | Exact match |
| 10 | `fee_schedules` | 793 | 793 | 0 | No | Exact match |
| 11 | `fee_components` | 2,562 | 2,562 | 0 | No | Exact match |
| 12 | `scholarships` | 226 | 226 | 0 | No | Exact match |
| 13 | `program_accreditations` | 10,788 | 10,788 | 0 | No | Exact match |
| 14 | `qualifications` | 4,734 | 4,734 | 0 | No | Exact match |
| 15 | `recognition_records` | 500 | 500 | 0 | No | Exact match |
| 16 | `fact_verifications` | 285 | 285 | 0 | No | Exact match |
| 17 | `change_log` | 1,368 | 1,368 | 0 | No | Exact match |
| **TOTAL** | **All 17 Tables** | **30,404** | **30,404** | **0** | **No** | **Pure arithmetic summation typo (`+1,000`) in Stage 6D prose; zero records added, removed, or regenerated.** |

---

## 2. Scholarship Transformation Assessment (`226` Rows)

- **Actual CSV Headers:** `scholarship_id, institution_id, name, scholarship_type, description, coverage_description, source_url, retrieved_at`
- **Finding:** `scholarships.csv` contains **no** `is_ongoing`, `deadline_date`, or `availability_status` column (`3` rows mention dates/sessions in free text; `223` do not).
- **Assessment:** Setting `is_ongoing = True` unconditionally in `stage6c_importer.py` **is not justified by source evidence** and infers ongoing availability.
- **Required Fix Before Stage 7 Import:** Alter `Scholarship.is_ongoing` to nullable `BOOLEAN NULL` (via Alembic migration) and set `is_ongoing = None` (`NULL` = unknown) in `stage6c_importer.py`. Public API `/api/v1/public/scholarships` already enforces `requires_portal_deadline_verification = TRUE` and emits the `VERIFY_SCHOLARSHIP_DEADLINE` caveat.

---

## 3. Accreditation `batch_bound` Assessment (`1,786` Rows)

- **Regulator Breakdown:** `PEC` (`962`), `NAEAC` (`347`), `PBC` (`222`), `NTC` (`160`), `PVMC` (`51`), `NCEAC` (`44`) = **`1,786`**.
- **Why End Date Is Missing:** Source directories publish only a starting batch/year or open dash (`"-"`, e.g. NCEAC `session_start = "29-Feb-2024"`, `session_end = "-"`). No expiry dates are manufactured.
- **Classification in `published_accreditations` (verified by `status_normalized`):**
  - `1,516` `accredited` → **`accredited_undated_caution`** (`0` classified as `currently_accredited`!)
  - `147` `recognized_college` → `listed_non_accredited`
  - `52` `zero_or_interim_phase` + `13` `conditional_or_provisional` → `conditional_or_in_process`
  - `56` `not_accredited` + `1` `expired` + `1` `needs_review` → **hard-excluded** (`0` rows exposed)

---

## 4. Publication-State Safety Verification
- `ControlledETLImporter.run(..., default_pub_state="draft")` ensures all `30,404` imported records begin in `draft` (zero auto-published).
- `PublicationWorkflowMixin` DB constraints (`chk_*_two_person_approval`, `chk_*_approval_metadata`) + `PublicationService.transition()` enforce `submitted_by <> approved_by` and log every state transition to append-only `audit_events` and `change_log`.
- All `12` `published_*` views filter `publication_state = 'published'`, excluding `draft`, `submitted`, `rejected`, `archived`, `suspended`, `needs_review`, `expired`, `fake_unrecognized`, and `not_accredited`.

---

## 5. Remaining Blockers & Final Verdict
- **Remaining Condition / Blocker Before Stage 7 Real Import:** Update `Scholarship.is_ongoing` to nullable `NULL` (`unknown`) in the SQLAlchemy model, Alembic migration, and `stage6c_importer.py` so `226` scholarships are not inferred as `is_ongoing = True`.

### Final Verdict: **READY WITH CONDITIONS**
Stopping here for human review. No files, datasets, or databases were modified.
