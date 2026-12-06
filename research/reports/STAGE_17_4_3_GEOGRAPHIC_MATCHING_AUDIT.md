# Stage 17.4.3 — Geographic Matching Audit

**Files Updated:** [career_guidance.py (Repo)](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/repositories/career_guidance.py), [recommendation_service.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/recommendation_service.py), [career_guidance.py (Schemas)](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/schemas/career_guidance.py), [CareerGuidanceWizard.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/career/CareerGuidanceWizard.tsx)

---

## 1. Fixes Implemented
1. **Campus-Only Geography:** `CareerGuidanceRepository` now projects `c.province_territory` and `c.city` **only when** `po.campus_id IS NOT NULL` and `po.is_campus_unresolved = FALSE` — never `i.province_territory` (HQ).
2. **Strict Default:** `willing_to_relocate` defaults to `False` in both `StudentGuidanceProfile` and `CareerGuidanceWizard.tsx`.
3. **Hard Geographic Filters Before Ranking:**
   - When `preferred_province` is set and `willing_to_relocate = False`, `campus_province` must equal `preferred_province` (missing/unresolved -> excluded).
   - When `preferred_city` is set and `willing_to_relocate = False`, `campus_city` must match `preferred_city` exactly (case-insensitive equality, no fuzzy matching; missing/unresolved -> excluded).
4. **Campus-by-Campus Deduplication:** `COMSATS Abbottabad` (`Khyber_Pakhtunkhwa`) is excluded for `ICT Islamabad`, while `COMSATS Islamabad — Main Campus` (`ICT`) qualifies.
