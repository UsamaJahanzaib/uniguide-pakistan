# Stage 6D — Final Real Dataset Compatibility Report

**Audit Scope:** All `17` Stage 5 staging CSVs (`31,404` total rows) in `research/staging/data/` audited strictly read-only against `ControlledETLImporter` and the Stage 6B/6C PostgreSQL schema.

## Issue Classification

| Severity | Count | Summary |
| :--- | ---: | :--- |
| **BLOCKER** | **0** | None. Zero duplicate PKs, zero broken FKs, zero date/numeric/UUID parse errors, zero `uq_programs_canonical` or `uq_sources_auth_url` collisions. |
| **HIGH** | **0** | None. |
| **MEDIUM** | **2** | 1. **`1,786` `batch_bound` accreditations** lack `valid_to_date` (safely routed to `accredited_undated_caution` in `published_accreditations`).<br>2. **Post-import approval workflow:** Real CSV rows import as `publication_state = 'draft'`; a controlled reviewer-approval batch script (preserving `submitted_by <> approved_by`) is needed after import before `published_*` views expose records. |
| **LOW** | **3** | 1. `4,607` valid nullable unresolved FKs (`20` `program_offerings.campus_id`, `4,576` `program_accreditations.matched_institution_id`, `11` `qualifications.matched_institution_id`).<br>2. `campuses.address`/`latitude`/`longitude` are empty (`NULL` in DB).<br>3. `eligibility_rules.structured_criteria` is `NULL` (`official_wording` preserved). |

## Explicit Verdict
**READY WITH CONDITIONS**

All `31,404` real Stage 5 records are 100% structurally and relationally compatible with the 17-table Stage 6B/6C PostgreSQL schema (`0` blockers, `0` rejections). Conditions for the authorized import stage:
1. Run `ControlledETLImporter.run("research/staging/data", dry_run=True)` first against the target development/staging DB and verify `17/17 PASS`.
2. Import with `default_pub_state='draft'` and execute a controlled two-person reviewer approval step so only verified records transition to `published`.

Stopping here for human review. No datasets or databases were modified.
