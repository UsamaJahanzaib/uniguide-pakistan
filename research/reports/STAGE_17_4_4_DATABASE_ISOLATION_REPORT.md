# Stage 17.4.4 — Database Isolation Report

**Date:** 2026-12-05

---

## 1. Before-and-After Database Integrity

| Database | Before Stage 17.4.4 | After Stage 17.4.4 | Status |
| :--- | :--- | :--- | :---: |
| `uniguide_test_6b` | `25` tables, `30,487` total rows, `285` `draft`, `0` `published`, `published_institutions = 0` | `25` tables, `30,487` total rows, `285` `draft`, `0` `published`, `published_institutions = 0` | **IDENTICAL** |
| `uniguide_preview_dev` | `25` tables, `30,487` total rows, `285` `draft`, `0` `published`, `published_institutions = 0` | `25` tables, `30,487` total rows, `285` `draft`, `0` `published`, `published_institutions = 0` | **IDENTICAL** |
| `uniguide_pytest_isolated` | `25` tables, `11` total rows, `2` `draft`, `0` `published` | `25` tables, `11` total rows, `2` `draft`, `0` `published` | **ISOLATED** |

## 2. Public vs. Preview Isolation
- `POST /api/v1/public/career-guidance/recommendations` returned `data_visibility_scope = "published"`, `total_candidates_evaluated = 0`, `recommendations = []`.
- `POST /api/v1/preview/career-guidance/recommendations` returned `data_visibility_scope = "preview"`, `is_preview_data = true`, and explicit `DEVELOPMENT PREVIEW DATA` notice.
