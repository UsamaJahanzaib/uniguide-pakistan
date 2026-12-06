# Stage 17.4.1 — Recommendation Service Verification

**File Audited:** [recommendation_service.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/recommendation_service.py)

---

## 1. Verification Checklist

| Requirement | Verified Behavior | Status |
| :--- | :--- | :---: |
| **Max 3 distinct universities** | `best_per_inst[:max_results]` with `max_results = 3`. Returns `0`, `1`, or `2` when fewer qualify. | **PASS** |
| **Duplicate institution elimination** | Groups scored candidates by `institution_id` and selects the single highest-scoring offering per university. | **PASS** |
| **Alternative campus handling** | Preserves distinct secondary campus names in `alternative_campuses`. | **PASS** |
| **Public/private filtering** | Excludes sector mismatches when `preferred_sector != "both"` and records `ExcludedCandidateSummary`. | **PASS** |
| **Province & relocation filtering** | Excludes out-of-province institutions when `willing_to_relocate=False` and `preferred_province` is set. | **PASS** |
| **Eligibility before ranking** | `EligibilityEvaluator.evaluate()` runs before `_score_candidate()`; `INELIGIBLE` candidates are excluded prior to ranking. | **PASS** |
| **Explicit versioned scoring** | `algorithm_version = "1.0.0"`, `scoring_version = "1.0.0"`, explicit weights (`0.35 / 0.25 / 0.20 / 0.10 / 0.10`). | **PASS** |
| **Inclusion & exclusion explanations** | `selection_reasons`, `preference_matches`, `preference_mismatches`, and `excluded_candidates` populated deterministically. | **PASS** |
| **No arbitrary recommendations** | Returns `recommendations = []` + `insufficient_data_notice` when no candidates qualify; attaches non-guarantee `disclaimer`. | **PASS** |
