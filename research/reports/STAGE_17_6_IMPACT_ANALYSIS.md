# Stage 17.6 — Impact Analysis

**Date:** 2026-12-06  
**Database Inspected (Read-Only):** `uniguide_test_6b`

---

## 1. Scope of Impact Across Retained Catalog
- **Institutions:** `19 / 285` institutions have `eligibility_rules` (`182` rules); `266 / 285` institutions have `0` eligibility rules.
- **Undergraduate Programs:** `1,164` total UG programs (`1,110` at the `19` institutions with rules; `54` at institutions with `0` rules).
- **Rules Supporting Safe Baseline Evaluation Today:** `0` rules can currently produce `ELIGIBLE` (because all `182` have `structured_criteria = NULL`), ensuring **`100%` of unverified rules remain `INSUFFICIENT_INFORMATION` / `UNKNOWN`** rather than falsely marking students eligible.
- **Graduate Leakage Risk Mitigated:** `84` graduate/doctoral rules (`43` MS/MPhil, `38` MS+PhD mixed, `3` offering-linked postgraduate) are now blocked from surfacing on undergraduate evaluations via `is_graduate_only_rule()`.
- **Human Review Queue:** `41` pilot correction proposals in Stage 17.3.1 + `1` PU 14-year ambiguous rule (`6619985b`) + `84` graduate-level tagging proposals + `89` non-pilot UG rules (`NEEDS_MORE_EVIDENCE`).
