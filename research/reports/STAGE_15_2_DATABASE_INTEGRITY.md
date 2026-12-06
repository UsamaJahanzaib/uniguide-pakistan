# Stage 15.2 — Database Integrity Report (`STAGE_15_2_DATABASE_INTEGRITY.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.2 — Pre/Post Database Integrity Verification  
**Date:** 2026-12-05  

---

## 1. Pre-Test vs. Post-Test Baseline Comparison (`uniguide_test_6b`)

| Metric | Pre-Test Baseline | Post-Test Check | Delta |
| :--- | :---: | :---: | :---: |
| Database | `uniguide_test_6b` | `uniguide_test_6b` | Unchanged |
| Alembic Revision | `0005_stage9b_app_role` | `0005_stage9b_app_role` | Unchanged |
| Table Count | `24` | `24` | `0` |
| Total Rows Across All Tables | `30,486` | `30,486` | `0` |
| `institutions` (`draft`) | `285` | `285` | `0` |
| All `12` `published_*` Views | `0` rows | `0` rows | `0` |
| `users` (`14` inactive: `7` researcher, `7` reviewer) | `14` (`is_active=False`) | `14` (`is_active=False`) | `0` |
| `audit_events` | `68` | `68` | `0` |
| `entity_revisions` | `0` | `0` | `0` |

---

## 2. Conclusion

Database integrity is **100% unchanged**. No accounts were created or activated, no records were modified, and no publication states changed.
