# Stage 17.2 — Test & Evaluation Strategy (`STAGE_17_2_TEST_STRATEGY.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17.2 Part G — 20-Case Evaluation Matrix & Test Suites  
**Date:** 2026-12-05  

---

## 1. Twenty Required Evaluation Cases

| # | Scenario | Expected Eligibility / Engine Behavior |
| :-: | :--- | :--- |
| 1 | FSc Pre-Engineering, sufficient marks (`75% >= 50%`) | `ELIGIBLE` (or `CONDITIONALLY_ELIGIBLE` if entry test required); marks met |
| 2 | FSc Pre-Medical -> degree with special subject rule | `ELIGIBLE` only if institution's verified rule allows Pre-Medical; else `INSUFFICIENT_INFORMATION` / `INELIGIBLE` |
| 3 | ICS -> computing degree | `ELIGIBLE` / `CONDITIONALLY_ELIGIBLE` per verified rule |
| 4 | A-Level with missing equivalence evidence | `CONDITIONALLY_ELIGIBLE` or `INSUFFICIENT_INFORMATION` with IBCC equivalence caveat |
| 5 | Student below published minimum marks (`45% < 50%`) | `INELIGIBLE` — excluded from recommended matches |
| 6 | Student with unknown subject compatibility | `INSUFFICIENT_INFORMATION` — never claim `ELIGIBLE` |
| 7 | Student with incomplete marks | `422` validation error or `INSUFFICIENT_INFORMATION` if awaiting results |
| 8 | Student awaiting results (`expected_marks`) | Flagged `unverified_student_estimate`; `CONDITIONALLY_ELIGIBLE` |
| 9 | Public-only preference | Only `sector='public'` ranked; `private` excluded or ranked 0 on sector |
| 10 | Private-only preference | Only `sector='private'` prioritized |
| 11 | Location preference (`city`/`province`) | Matching campus/city scores higher; `willing_to_relocate=false` filters/penalizes distant cities |
| 12 | No suitable programs | Returns `0` recommendations + honest `insufficient_data_notice` / alternative guidance |
| 13 | Only 1 eligible university | Returns **1** recommendation (never pads to 3) |
| 14 | > 3 eligible candidates | Deterministic top `3` returned with explicit score breakdown |
| 15 | Historical or stale admission info | Never labeled `currently_open`; freshness warning attached |
| 16 | Missing campus linkage (`campus_id IS NULL`) | `is_campus_unresolved = true` warning displayed |
| 17 | Conflicting eligibility evidence | `NEEDS_MANUAL_VERIFICATION` caveat surfaced |
| 18 | Draft-only dataset (public mode) | Returns `0` recommendations (`published_*` views empty) |
| 19 | Preview-mode dataset | Returns preview recommendations visibly labeled `data_visibility_scope: "preview"` |
| 20 | Published verified dataset | Returns authoritative recommendations from `published_*` views |

---

## 2. Automated Test Suites

- **Unit:** Eligibility evaluator (`>=` / `<` marks, `NULL` marks, awaiting results), subject compatibility (`required`/`excluded`/`unverified`), weighted preference ranking (`1.0.0` determinism & tie-breaking).
- **Integration:** FastAPI `POST /recommendations` (`200`, `422` invalid marks, `429` rate limit, `uniguide_public_ro` read-only enforcement, preview vs. public isolation).
- **Reproducibility & Regression:** Identical profile + snapshot yields byte-identical JSON; existing `38` frontend and `9` backend tests remain passing.
