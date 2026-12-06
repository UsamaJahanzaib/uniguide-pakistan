# Stage 17.4.4 — Scoring & Ranking Audit

**Date:** 2026-12-05  
**Component:** [recommendation_service.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/recommendation_service.py)

---

## 1. Audit Findings
- **Versioning:** `algorithm_version = "1.1.0"`, `scoring_version = "1.0.0"`.
- **Weights Sum:** `0.35 + 0.25 + 0.20 + 0.10 + 0.10 = 1.00` (verified by `test_scoring_determinism_and_weight_sum`).
- **Pre-Ranking Hard Gates:** Program match, campus city/province, sector, and `INELIGIBLE` exclusion all execute before `_score_candidate()`.
- **Determinism:** Identical inputs produce byte-identical ranked outputs and `score_breakdown` maps.
- **Missing Data Penalty:** `INSUFFICIENT_INFORMATION` receives `0.30 * 0.35 = 0.105` (vs `0.35` for `ELIGIBLE`); unknown/closed admissions receive `0.25 * 0.10 = 0.025` (vs `0.10` for `currently_open`). Missing data never inflates score.
- **Disclaimer:** Every recommendation carries a non-guarantee disclaimer distinguishing score from merit/admission probability.
