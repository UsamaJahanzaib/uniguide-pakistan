# Stage 14.5 — Integration Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## 1. Integration Coverage

- **Real FastAPI + `uniguide_test_6b` (Stage 14.3):** Verified `GET /api/v1/public/admissions?scope=all` returns `200` (`items: []`, `total: 0`) with `285` draft institutions preserved and `0` published records.
- **Populated Synthetic Fixture Browser Integration (Stage 14.5):** Verified `/admissions` across `scope=current` (`1` open cycle), `scope=all` (all `6` backend admission states + missing/null dates), Admission Details `Modal` (`Escape`, backdrop, inside-click, focus restoration), invalid `scope` URL recovery, `EmptyState`, and `/programs/{id}` `structured_criteria` rendering (`0` console errors).
- **Governance:** Zero real records modified; zero draft records published; zero admin endpoints used by public pages.
