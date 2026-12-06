# Stage 8B — Migration Integrity Audit (`STAGE_8B_MIGRATION_AUDIT.md`)

**Date:** 2026-12-02  
**Target Environment:** Isolated PostgreSQL 16.6 (`uniguide_stage8b_disposable` for destructive migration tests; `uniguide_test_6b` preserved intact)  
**Latest Alembic Revision:** `0004_stage8a_entity_revisions`

---

## 1. Scope & Safety Controls

- All destructive migration operations (empty-DB `upgrade head`, `downgrade 0003_stage6d2_scholarships`, re-upgrade to `0004_stage8a_entity_revisions`, and `alembic.autogenerate.compare_metadata`) were executed strictly against an isolated disposable database `uniguide_stage8b_disposable`, which was dropped after verification.
- The imported dataset database `uniguide_test_6b` (`285` `draft` institutions, `0` published records) was not downgraded or modified.

---

## 2. Findings & Remediation

### Issue Found During Clean-Database Upgrade
During Audit 1, running `alembic upgrade head` on an empty database revealed a migration bug in `backend/alembic/versions/0001_stage6b_production_baseline.py`:
- `0001_stage6b_production_baseline.py` previously invoked `Base.metadata.create_all(bind=bind)` unconditionally, which included the `entity_revisions` table later added to SQLAlchemy `Base.metadata` in Stage 8A.
- Consequently, stepping from `0003_stage6d2_scholarships` to `0004_stage8a_entity_revisions` on a fresh database raised `DuplicateTable: entity_revisions`.

### Remediation Applied
- Updated `backend/alembic/versions/0001_stage6b_production_baseline.py` to exclude `entity_revisions` from `0001`'s `create_all` and `drop_all` (`baseline_tables = [t for t in Base.metadata.sorted_tables if t.name != "entity_revisions"]`), preserving `0004_stage8a_entity_revisions` as the sole owner of `entity_revisions`.

---

## 3. Verification Results

| Check | Result | Observed Evidence |
| --- | --- | --- |
| Clean empty DB -> `upgrade head` (`0001` -> `0004`) | **PASS** | `alembic_head: "0004_stage8a_entity_revisions"` |
| `0003` -> `0004` upgrade | **PASS** | Completed cleanly on disposable DB |
| `0004` -> `0003` downgrade | **PASS** | `downgrade_0003_and_reupgrade_0004: true` |
| `0003` -> `0004` re-upgrade | **PASS** | `downgrade_0003_and_reupgrade_0004: true` |
| SQLAlchemy `compare_metadata` schema drift check | **PASS** | `compare_metadata_diffs_count: 0` |

### Verified `entity_revisions` Constraints
Observed in PostgreSQL catalog on `uniguide_stage8b_disposable`:
- `chk_rev_approval_metadata`
- `chk_rev_state`
- `chk_rev_two_person_approval`
- `entity_revisions_approved_by_fkey`
- `entity_revisions_pkey`
- `entity_revisions_submitted_by_fkey`

---

## 4. Verdict

**PASS** — Migration chain `0001` through `0004_stage8a_entity_revisions` is clean, idempotently reversible on disposable databases, and has zero schema drift (`compare_metadata_diffs_count: 0`).
