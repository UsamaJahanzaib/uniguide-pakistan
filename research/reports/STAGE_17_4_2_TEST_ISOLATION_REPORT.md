# Stage 17.4.2 — Test Isolation Report

**Date:** 2026-12-05  
**Modified File:** [conftest.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/tests/conftest.py)

---

## 1. Isolation Fix Implemented
- Changed `TEST_DB_NAME` from `"uniguide_test_6b"` to `"uniguide_pytest_isolated"`.
- Added `ALLOWED_DISPOSABLE_TEST_DBS = frozenset({"uniguide_pytest_isolated"})` and explicit runtime guards **both** at module import and immediately before `DROP DATABASE`, refusing any target not in `ALLOWED_DISPOSABLE_TEST_DBS` or matching `"uniguide_test_6b"` / `"uniguide_preview_dev"`.
- Explicitly set `cfg.set_main_option("sqlalchemy.url", TEST_DATABASE_URL)` in `get_alembic_config()` so Alembic upgrades/downgrades run strictly against `uniguide_pytest_isolated`.
- Audited all other test files: only `backend/tests/test_stage15_3_preview.py` and `backend/tests/test_stage17_4_career_guidance.py` reference `uniguide_test_6b`, and both are strictly read-only.

---

## 2. Scoped Verification
- Executed `pytest -c pyproject.toml ../tests/test_db_migrations.py -v` from `backend/`: **5 passed, 0 failed** (`2.15s`).
- Confirmed `uniguide_pytest_isolated` was created and migrated (`11` total rows, `2` `draft` institutions).
- Confirmed `uniguide_test_6b` remained identical (`30,486` domain rows, `285` `draft`, `0` `published`) and `uniguide_preview_dev` remained identical (`30,487` total rows, `285` `draft`, `0` `published`).
