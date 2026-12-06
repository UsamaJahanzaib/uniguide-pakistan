# Stage 6A.1 — Specification Reconciliation Report (Task 6)

| Reconciliation Check | Cross-Verified Artifacts | Status | Notes |
| :--- | :--- | :--- | :--- |
| **SQL Views ↔ Publication Contracts** | `STAGE_6A1_PUBLICATION_VIEWS.sql` ↔ `STAGE_6A_PUBLICATION_CONTRACT.md` | **PASS** | Date-based `valid_to_date` replaces regex; `published_current_*` & `published_historical_*` views enforce freshness at DB layer; `publication_state = 'published'` enforced on all 9 views. |
| **API Schemas ↔ SQL Outputs** | `STAGE_6A1_API_CONTRACTS.md` ↔ `STAGE_6A1_PUBLICATION_VIEWS.sql` | **PASS** | `ProvenanceRef` (`source_url`, `retrieved_at`, `provenance_status`) required on all nested objects; `caveats[]` required on `/public/compare`; degraded states (`source_unavailable`, `source_inaccessible`) handled without fabrication. |
| **DB Entities ↔ API Requirements** | `STAGE_6A1_SCHEMA_REFINEMENTS.md` & `STAGE_6A1_SECURITY_SCHEMA.md` ↔ APIs | **PASS** | `valid_to_date`, `session_start_year`/`session_end_year`, `users`, `user_sessions`, `audit_events`, and `publication_state` columns satisfy all public and admin endpoints. |
| **Authorization ↔ Admin Workflows** | `STAGE_6A1_SECURITY_SCHEMA.md` ↔ `STAGE_6A_SECURITY_DESIGN.md` | **PASS** | `chk_two_person_approval` enforces `submitted_by <> approved_by` in PostgreSQL; `uniguide_public_ro` restricted strictly to `published_*` views. |
| **History & Provenance Preservation** | `change_log` + `audit_events` + `published_historical_*` | **PASS** | Historical admissions, fees, and accreditations remain queryable in dedicated historical views without polluting current views. |
| **National Expansion Support** | `STAGE_6A1_NATIONAL_EXPANSION_SCHEMA.md` | **PASS** | `institution_affiliations` (1,929 colleges), extended `qualifications` (full PQR + NQF 1–8), and `eligibility_rules.structured_criteria` JSONB ready for Alembic baseline. |
