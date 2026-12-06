# Stage 17.4 — Engine Architecture

**Date:** 2026-12-05  
**Algorithm Version:** `1.0.0` | **Scoring Version:** `1.0.0`

---

## 1. Layered Backend Architecture
1. **API Layer:** [career_guidance.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/api/v1/career_guidance.py) mounted inside `build_public_router` ([public.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/api/v1/public.py)), automatically exposing both `/api/v1/public/career-guidance/*` (`published_*` views via `get_public_db`) and `/api/v1/preview/career-guidance/*` (`preview_*` views via `get_preview_db`, enabled only when `ENABLE_PREVIEW_MODE=true` and `APP_ENV != "production"`).
2. **Schema & Validation Layer:** [career_guidance.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/schemas/career_guidance.py) — Pydantic v2 models (`StudentGuidanceProfile`, `ProgramEligibilityEvaluation`, `GuidanceRecommendationResponse`) enforcing server-side marks, SSC, and query validation without persisting student data.
3. **Read-Only Repository Layer:** [career_guidance.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/repositories/career_guidance.py) — queries strictly `ALLOWED_VIEW_PREFIXES` (`published_` or `preview_`) views (`institutions`, `programs`, `program_offerings`, `campuses`, `eligibility_rules`, `current_admissions`).
4. **Domain Services:**
   - [eligibility_evaluator.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/eligibility_evaluator.py) — pure 10-dimension `EligibilityEvaluator`.
   - [recommendation_service.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/recommendation_service.py) — hard eligibility gate, preference filters, explicit weighted scoring, institution deduplication, and explainability assembly.

---

## 2. Pipeline Flow
`StudentGuidanceProfile (validated)` -> `CareerGuidanceRepository.fetch_candidates_and_rules` -> `Sector & Relocation Filters` -> `EligibilityEvaluator (10 dimensions)` -> `Hard Gate (exclude INELIGIBLE)` -> `Weighted Scoring (v1.0.0)` -> `Per-Institution Deduplication` -> `Top <= 3 Distinct Universities + Excluded Summaries`
