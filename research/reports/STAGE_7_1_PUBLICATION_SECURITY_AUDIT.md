# Stage 7.1 — Audit 4: Publication Security Audit

## 1. PostgreSQL `uniguide_public_ro` Privileges (`information_schema.role_table_grants`)
`uniguide_public_ro` holds `SELECT` **only** on the `12` `published_*` views (`published_accreditations`, `published_campuses`, `published_current_admissions`, `published_current_fee_schedules`, `published_eligibility_rules`, `published_fee_components`, `published_historical_admissions`, `published_historical_fee_schedules`, `published_institutions`, `published_program_offerings`, `published_programs`, `published_scholarships`) and **zero** privileges on any base table.

## 2. Live PostgreSQL Privilege Enforcement Tests (`SET LOCAL ROLE uniguide_public_ro`)
- `SELECT COUNT(*) FROM users` → **InsufficientPrivilege (BLOCKED)** — `PASS`
- `SELECT COUNT(*) FROM institutions` → **InsufficientPrivilege (BLOCKED)** — `PASS`
- `SELECT COUNT(*) FROM audit_events` → **InsufficientPrivilege (BLOCKED)** — `PASS`
- `SELECT COUNT(*) FROM user_sessions` → **InsufficientPrivilege (BLOCKED)** — `PASS`
- `SELECT COUNT(*) FROM change_log` → **InsufficientPrivilege (BLOCKED)** — `PASS`
- `INSERT INTO published_institutions ...` → **InsufficientPrivilege (BLOCKED)** — `PASS`
- `UPDATE published_institutions ...` → **InsufficientPrivilege (BLOCKED)** — `PASS`
- `DELETE FROM published_institutions` → **InsufficientPrivilege (BLOCKED)** — `PASS`
- `TRUNCATE institutions` → **InsufficientPrivilege (BLOCKED)** — `PASS`
- `DROP VIEW published_institutions` → **InsufficientPrivilege (BLOCKED)** — `PASS`

## 3. Two-Person Approval & Transition Constraints (`pg_constraint`)
- **`22` active constraints** verified in `pg_constraint` across all `11` publishable tables (`chk_*_two_person_approval` enforcing `submitted_by <> approved_by`, and `chk_*_approval_metadata` enforcing `approved_by IS NOT NULL AND approved_at IS NOT NULL`).
- Confirmed in Stage 7 `task-1582` that attempting `UPDATE institutions SET publication_state = 'published'` without approval metadata raises `CheckViolation: chk_inst_approval_metadata`.

**Audit 4 Status:** **PASS**
