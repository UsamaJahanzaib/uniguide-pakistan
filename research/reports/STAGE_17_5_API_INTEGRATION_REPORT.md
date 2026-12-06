# Stage 17.5 — API Integration Report

**Date:** 2026-12-05  
**Modified Files:**
- [api.ts](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/types/api.ts)
- [publicApi.ts](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/services/publicApi.ts)
- [usePublicQueries.ts](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/hooks/usePublicQueries.ts)

---

## 1. Integrated Stage 17.4 Endpoints
All requests route through `API_SCOPE_PREFIX` (`'/preview'` when `ENV.ENABLE_PREVIEW_MODE` is true in dev, `'/public'` otherwise):

| Endpoint | Hook / Method | Purpose |
| :--- | :--- | :--- |
| `GET /api/v1/{scope}/career-guidance/qualifications` | `useCareerQualificationsQuery` | Fetches `10` qualifications, `10` subject groups, and `7` provinces. |
| `GET /api/v1/{scope}/career-guidance/degrees` | `useCareerDegreesQuery` | Searches available undergraduate degree titles and offering counts. |
| `POST /api/v1/{scope}/career-guidance/profile/validate` | `useValidateCareerProfileMutation` | Runs server-side validation and surfaces profile warnings before Step 6. |
| `POST /api/v1/{scope}/career-guidance/recommendations` | `useCareerRecommendationsMutation` | Evaluates eligibility and returns `0..3` explained university matches. |

## 2. Error & Validation Handling
- Client-side validation blocks impossible marks (`obtained > total`, negative, or zero total) before advancing Step 2, while `POST .../profile/validate` and `POST .../recommendations` remain authoritative server-side.
- API errors normalize via `normalizeApiError(err).message` into an accessible `role="alert"` banner.
