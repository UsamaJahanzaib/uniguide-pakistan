# Production Readiness Audit — Deterministic Career Recommendation Engine

**Audit Date:** 2026-12-06  
**Inspected Files:**
- [recommendation_service.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/recommendation_service.py)
- [career_guidance.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/schemas/career_guidance.py)
- [public.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/api/v1/public.py)

---

## 1. Architecture & Safety Guarantees
- **100% Deterministic (No LLM in Matching/Eligibility/Scoring):**
  - `RecommendationService` (`ALGORITHM_VERSION = "1.1.0"`, `SCORING_VERSION = "1.0.0"`) uses deterministic title matching (`program_matcher.match_program_title`), strict campus/province filtering, and 10-dimension eligibility evaluation (`EligibilityEvaluator`).
- **Explicit Scoring Weights (`WEIGHTS`):**
  - `eligibility_tier`: `0.35`
  - `program_match`: `0.25`
  - `location_match`: `0.20`
  - `sector_match`: `0.10`
  - `admission_freshness`: `0.10`
- **No Fabricated Eligibility:**
  - Unverified or unpopulated rules produce `UNKNOWN` / `INSUFFICIENT_INFORMATION` rather than guessing `ELIGIBLE`.
  - Governance notice explicitly distinguishes `published_*` mode from `preview_*` mode.

---

## 2. Live Verification Results (2026-12-06)

### 2.1 Public Mode (`/api/v1/public/career-guidance/recommendations`)
- **Input:** FSc Pre-Engineering (`902/1100`, `82.0%`), SSC `900/1100` (`81.82%`), `"Bachelor of Software Engineering"`, `ICT`, `Islamabad`, `willing_to_relocate: false`.
- **Result:** HTTP `200 OK`, `data_visibility_scope: "published"`, `is_preview_data: false`, `total_candidates_evaluated: 0`, `recommendations: []` (expected because `0` institutions/offerings are published).

### 2.2 Preview Mode (`/api/v1/preview/career-guidance/recommendations`)
- **Input:** Same student profile (`fsc_pre_eng`, `902/1100`, `"Bachelor of Software Engineering"`, `ICT`, `Islamabad`).
- **Result:** HTTP `200 OK`, `data_visibility_scope: "preview"`, `total_candidates_evaluated: 36`, `recommendations` (`3` returned):
  1. **Air University** — `Bachelor of Software Engineering (PEC)`
  2. **COMSATS University, Islamabad** — `BS Software Engineering`
  3. **National University of Computer & Emerging Sciences** — `Bachelor of Science (Software Engineering)`

---

## 3. Production Readiness Assessment
- **Engine Logic:** **Production-ready.** Accurate discipline matching, geographic accuracy, explainability, and conservative safety are all verified.
- **Data Dependency:** **Blocked by data/governance.** Until `structured_criteria` on `eligibility_rules` are human-approved and target institutions/programs are published, public users receive `0` recommendations.
