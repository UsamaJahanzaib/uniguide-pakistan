# Stage 17.4 — Recommendation Service Specification

**Implementation:** [recommendation_service.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/recommendation_service.py)

---

## 1. Pre-Ranking Gates & Filtering
1. **Sector filter:** Excludes institutions whose `sector` does not match `preferred_sector` (unless `"both"`), recording an `ExcludedCandidateSummary`.
2. **Non-relocation province filter:** If `willing_to_relocate = false` and `preferred_province` is set, excludes out-of-province institutions with an `ExcludedCandidateSummary`.
3. **Hard eligibility gate:** Evaluates all 10 dimensions before ranking; `INELIGIBLE` candidates are excluded with unmet requirement details.

---

## 2. Explicit Versioned Scoring (`scoring_version = "1.0.0"`)
| Component | Weight | Rule |
| :--- | :---: | :--- |
| `eligibility_tier` | `0.35` | `ELIGIBLE = 1.0`, `CONDITIONALLY_ELIGIBLE = 0.75`, `INSUFFICIENT_INFORMATION = 0.30` |
| `program_match` | `0.25` | Exact title = `1.0`, all tokens = `0.85`, substring = `0.70`, broad discipline = `0.45` |
| `location_match` | `0.20` | Exact city = `1.0`, same province = `0.70`, no location preference = `0.70`, relocate = `0.40`, else `0.0` |
| `sector_match` | `0.10` | Matches `preferred_sector` / `both` = `1.0`, else `0.0` |
| `admission_freshness` | `0.10` | `open` / `currently_open` = `1.0`, `upcoming` / `not_announced` = `0.70`, else `0.25` |

---

## 3. Deduplication & Output Cap
- Candidates are grouped by `institution_id` so multiple campuses never produce duplicate university cards; the highest-scoring campus/offering is selected and other campuses are listed in `alternative_campuses`.
- Returns at most **3 distinct universities**; if fewer qualify, returns `0`, `1`, or `2` with `insufficient_data_notice`.
- Every recommendation carries an explicit non-guarantee disclaimer.
