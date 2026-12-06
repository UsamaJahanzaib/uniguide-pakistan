# Stage 17.4 — API Implementation

**Router:** [career_guidance.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/api/v1/career_guidance.py)  
**Schemas:** [career_guidance.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/schemas/career_guidance.py)

---

## 1. Endpoints Implemented
Mounted under both `/api/v1/public/career-guidance/*` (production `published_*` views) and `/api/v1/preview/career-guidance/*` (dev-only `preview_*` views):

| Method & Path | Purpose | Request / Query | Response Model |
| :--- | :--- | :--- | :--- |
| `GET .../qualifications` | Supported qualifications, subject groups, and provinces | None | `QualificationsMetadataResponse` |
| `GET .../degrees` | Available degree titles & offering counts | `q`, `level`, `limit` | `DegreesMetadataResponse` |
| `POST .../profile/validate` | Server-side marks, SSC, and profile validation | `StudentGuidanceProfile` | `ProfileValidationResponse` |
| `POST .../evaluate` | Evaluate eligibility across matching programs | `StudentGuidanceProfile` | `GuidanceEvaluateResponse` |
| `POST .../recommendations` | Generate up to 3 explained university recommendations | `StudentGuidanceProfile` | `GuidanceRecommendationResponse` |

## 2. Error Handling, Rate Limiting & Isolation
- Invalid marks (`obtained_marks > total_marks`), partial SSC marks, or invalid enums return standard FastAPI/Pydantic `422` errors.
- Inherits existing `rate_limit_middleware` and `attach_request_id` middleware in [main.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/main.py).
- Exposes only Pydantic DTOs, never internal SQLAlchemy models.
