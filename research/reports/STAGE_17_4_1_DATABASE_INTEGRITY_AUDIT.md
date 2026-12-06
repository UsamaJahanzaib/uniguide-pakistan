# Stage 17.4.1 — Database Integrity Audit

**Date:** 2026-12-05  
**Mode:** Strictly Read-Only Investigation

---

## 1. Root Cause of `uniguide_test_6b` State Change
1. [pyproject.toml](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/pyproject.toml) sets `testpaths = ["../tests"]`, so running `pytest -q` from `backend/` executes the root `tests/` suite.
2. [conftest.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/tests/conftest.py) defines an `autouse=True, scope="session"` fixture `isolated_test_database()` that hardcodes `TEST_DB_NAME = "uniguide_test_6b"` and executes `DROP DATABASE IF EXISTS uniguide_test_6b; CREATE DATABASE uniguide_test_6b;` followed by `alembic upgrade head`.
3. Subsequent tests in `tests/` (`test_publication_views.py`, `test_public_api.py`, `test_stage6d2_scholarships.py`, etc.) insert synthetic test institutions and publish `4` of them, leaving `uniguide_test_6b` with `335` domain rows (`336` including `alembic_version`).

---

## 2. Database Inventory Table (Read-Only Inspection)

| Database Name | Base Tables | Total Rows (incl. `alembic_version`) | Institutions by `publication_state` | `programs` | `eligibility_rules` | `published_institutions` View | Safe for Intended Purpose? |
| :--- | :---: | :---: | :--- | :---: | :---: | :---: | :--- |
| `uniguide_test_6b` | 25 | 336 (335 data) | `draft`: 6, `published`: 6 | 6 | 3 | **4** (synthetic test rows) | **NO — Overwritten by `tests/conftest.py`; exposes 4 test rows on `/public/*`.** |
| `uniguide_preview_dev` | 25 | 30,487 (30,486 data) | `draft`: 285, `published`: 0 | 2,621 | 182 | **0** | **YES — Intact 285-institution preview dataset with `preview_*` & `published_*` views.** |
| `uniguide_stage5b_test` | 0 | 0 | — | — | — | — | Empty disposable database. |
| `postgres` | 0 | 0 | — | — | — | — | System database. |

---

## 3. Preserved Backups & Live Exposure Finding
- **Full 30,486-row snapshot preserved:** `scratch/uniguide_test_6b_stage15_3_snapshot.sql` (`11,754,575` bytes, `2026-12-05 1:19:48 PM`), plus `uniguide_preview_dev` (`30,486` data rows).
- **Live exposure confirmed:** `GET http://127.0.0.1:8000/api/v1/public/universities` (running daemon `task-3488` configured with `DATABASE_URL=.../uniguide_test_6b`) currently returns HTTP `200` with the 4 synthetic test-published institutions (`Alpha Tech 40d684`, `Pub Pending Uni`, `Sch Uni ecc11e`, `Workflow Uni`).
- **No unauthorized restore performed:** Per Stage 17.4.1 safety rules, `uniguide_test_6b` was not restored during this audit.
