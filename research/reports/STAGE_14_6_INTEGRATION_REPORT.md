# Stage 14.6 — Integration Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## 1. Database Safety Verification (Before & After)

Verified directly against `uniguide_test_6b` (`127.0.0.1:55432`, Alembic `0005_stage9b_app_role`) before and after Stage 14.6:
- **Pre-Implementation:** `24` tables, `30,486` total rows, `institutions`: `[('draft', 285)]`, all `12` `published_*` views: `0` rows (`change_log=1368`, `audit_events=68`).
- **Post-Implementation:** `24` tables, `30,486` total rows, `institutions`: `[('draft', 285)]`, all `12` `published_*` views: `0` rows (`change_log=1368`, `audit_events=68`).
- Zero real university records were modified or published.

## 2. Integration Summary

- **Verified against Real Backend (Stage 14.3):** `GET /api/v1/public/fees?scope=all` and `GET /api/v1/public/scholarships` returned `200` (`items: []`, `total: 0`).
- **Tested using Synthetic Fixtures (Stage 14.6):** Populated `/fees` (`14` schedules: PKR, USD, offering-specific, `historical`, `undated_uncertain`), `/scholarships` (`14` scholarships: `ongoing`, `closed_or_one_time`, `unknown`), and `/universities/synth-tech-uni` (`Fees (14)` and `Scholarships (14)` tabs) verified in a real browser (`983eedad-c52c-4b6e-b95e-03e2eb5f7488`).
