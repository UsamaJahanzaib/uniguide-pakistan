# Stage 17.4.1 — Test Isolation Audit

**Files Audited:** [pyproject.toml](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/pyproject.toml), [conftest.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/tests/conftest.py), `tests/*.py`, `backend/tests/*.py`

---

## 1. Test Suite Isolation Classification

| Test File / Directory | Target DB | Mutates DB? | Safe Cleanup? | Risk to Retained `uniguide_test_6b` |
| :--- | :--- | :---: | :---: | :--- |
| `tests/conftest.py` + `tests/test_*.py` (7 test files) | Hardcoded `uniguide_test_6b` | **YES (`DROP DATABASE` + `alembic upgrade` + test inserts)** | **NO** — leaves 335 test rows & 4 published test institutions | **CRITICAL — Overwrites `uniguide_test_6b` whenever `pytest` runs `../tests`.** |
| `backend/tests/test_stage10_11_unit.py` | None (in-memory unit tests) | No | Yes | None |
| `backend/tests/test_stage15_3_preview.py` | `uniguide_test_6b` & `uniguide_preview_dev` (read-only) | No (verifies `UPDATE` fails under `uniguide_public_ro`) | Yes | None |
| `backend/tests/test_stage17_4_career_guidance.py` | In-memory synthetic fixtures + read-only `TestClient` | No | Yes | None |

---

## 2. Root Cause & Required Remediation (Pending Authorization)
1. `backend/pyproject.toml` sets `testpaths = ["../tests"]`, causing `pytest` from `backend/` to execute the destructive root `tests/` suite.
2. `tests/conftest.py` hardcodes `TEST_DB_NAME = "uniguide_test_6b"` instead of a dedicated disposable test database (e.g., `uniguide_pytest_isolated` or `uniguide_stage5b_test`).
3. **Until `tests/conftest.py` is repointed to an isolated test DB, running the full `tests/` regression suite is UNSAFE for `uniguide_test_6b`.**
