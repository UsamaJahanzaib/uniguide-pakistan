# Stage 17.4.5 — Database Integrity Report

**Date:** 2026-12-05

---

## 1. Before-and-After Database Integrity Comparison

| Database | Before Stage 17.4.5 | After Stage 17.4.5 | Status |
| :--- | :--- | :--- | :---: |
| `uniguide_test_6b` | `25` tables, `30,487` total rows, `285` `draft`, `0` `published`, `2,621` programs, `182` rules, `published_institutions = 0` | `25` tables, `30,487` total rows, `285` `draft`, `0` `published`, `2,621` programs, `182` rules, `published_institutions = 0` | **IDENTICAL** |
| `uniguide_preview_dev` | `25` tables, `30,487` total rows, `285` `draft`, `0` `published`, `2,621` programs, `182` rules, `published_institutions = 0` | `25` tables, `30,487` total rows, `285` `draft`, `0` `published`, `2,621` programs, `182` rules, `published_institutions = 0` | **IDENTICAL** |
| `uniguide_pytest_isolated` | `25` tables, `11` total rows, `2` `draft`, `0` `published` | `25` tables, `336` total rows, `6` `draft`, `6` `published` (root `tests/` disposable fixture state) | **ISOLATED** |
