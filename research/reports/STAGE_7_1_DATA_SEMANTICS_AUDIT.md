# Stage 7.1 — Audit 3: Data Semantics Audit

Direct PostgreSQL query results on `uniguide_test_6b`:

| Condition Audited | Observed PostgreSQL Count | Status |
| :--- | :--- | :---: |
| All `285` institutions remain in `draft` state | `institutions_draft = 285`, `institutions_non_draft = 0` | **PASS** |
| No real imported records approved or published | `published_institutions_view = 0`, `published_accreditations_view = 0` | **PASS** |
| Batch-bound accreditations (`1,786`) not promoted to `currently_accredited` | `acc_batch_bound_valid_to_null = 1,786` (`valid_to_date IS NULL` → `accredited_undated_caution` in view) | **PASS** |
| Undated accreditations (`6,771`) remain cautious | `acc_undated_valid_to_null = 6,771` | **PASS** |
| Scholarship availability remains `NULL`/unknown | `scholarships_null_is_ongoing = 226`, `scholarships_non_null_is_ongoing = 0` | **PASS** |
| Historical admissions not exposed as currently open | `24` source-`open` cycles vs `13` with `application_deadline_date >= CURRENT_DATE` (`published_current_admissions` filters by `CURRENT_DATE`) | **PASS** |
| Historical fee schedules separated from current | `fee_schedules_pre_2025 = 1` (routed to `published_historical_fee_schedules`) | **PASS** |
| Missing campus relationships remain `NULL` | `offerings_null_campus = 20` | **PASS** |
| Unresolved accreditation institution matches remain `NULL` | `acc_null_inst = 4,576` | **PASS** |
| Source provenance connected | `sources_count = 1,605` (`0` broken `fact_verifications.source_id`) | **PASS** |
| No affiliated college promoted to independent university | `institutions = 285` (HEC-only), `affiliations_count = 0` | **PASS** |

**Audit 3 Status:** **PASS**
