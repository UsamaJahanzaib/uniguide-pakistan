# Stage 7 — Public API Smoke Test Report

## 1. Draft-State Check (Committed State of `uniguide_test_6b`)
With all `30,404` records in `publication_state = 'draft'`:
- `GET /api/v1/public/universities` → `total = 0`
- `GET /api/v1/public/programs` → `total = 0`
- `GET /api/v1/public/admissions` → `total = 0`
- `GET /api/v1/public/fees` → `total = 0`
- `GET /api/v1/public/scholarships` → `total = 0`
- `GET /api/v1/public/accreditations` → `total = 0`

## 2. Rolled-Back Transaction Smoke Test on Real Imported Data
Executed inside a single transaction (`SET LOCAL ROLE uniguide_public_ro`, rolled back at end so `0` records were published):
- `GET /api/v1/public/universities?q=COMSATS` → `total = 1`
- `GET /api/v1/public/universities/{slug}` & `/campuses` → `7` campuses (`1` documented main + `6` recognized sub-campuses)
- `GET /api/v1/public/programs?institution_id={comsats_id}` → `111` canonical programs; `GET /offerings` → `268` offerings
- `GET /api/v1/public/programs/{prog_id}` → `2` offerings returned with provenance
- `GET /api/v1/public/programs/{prog_id}/eligibility` → `eligibility_status = "verified"`
- `GET /api/v1/public/admissions?scope=current` → `13` open; `scope=historical` → `48` closed/stale/upcoming
- `GET /api/v1/public/fees?scope=current` → `786`; `scope=historical` → `7`
- `GET /api/v1/public/scholarships?institution_id={comsats_id}` → `10` scholarships, `availability_status = "unknown"`
- `GET /api/v1/public/accreditations?institution_id={comsats_id}` → `187`
- `POST /api/v1/public/compare` (COMSATS + program) → `compare_prog_caveats_count = 49` caveats preserved

**Constraint Proof:** Attempting to set `publication_state = 'published'` without `approved_by`/`approved_at` raised PostgreSQL `CheckViolation: chk_inst_approval_metadata`.
