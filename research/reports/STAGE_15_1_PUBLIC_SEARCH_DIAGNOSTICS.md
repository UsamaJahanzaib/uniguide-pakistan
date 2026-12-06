# Stage 15.1 — Public Search Diagnostics (`STAGE_15_1_PUBLIC_SEARCH_DIAGNOSTICS.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.1 — Public Search API & Frontend Diagnostics (Read-Only)  
**Date:** 2026-12-05  

---

## 1. Live Backend Search API Diagnostics (`http://127.0.0.1:8000`)

All requests were executed directly against the running FastAPI backend connected to `uniguide_test_6b`:

| Test Case | Request | HTTP Status | Observed Response |
| :--- | :--- | :---: | :--- |
| Unfiltered list | `GET /api/v1/public/universities` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` |
| Search by name | `GET /api/v1/public/universities?q=NUST` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` |
| Search by city in `q` | `GET /api/v1/public/universities?q=Lahore` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` |
| City filter | `GET /api/v1/public/universities?city=Islamabad` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` |
| Province filter | `GET /api/v1/public/universities?province=Punjab` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` |
| Multi-filter + sort | `GET /api/v1/public/universities?sector=public&institution_type=university&sort=city` | `200` | `{"items":[],"total":0,"page":1,"page_size":20,"total_pages":0}` |
| Pagination | `GET /api/v1/public/universities?page=2&page_size=50` | `200` | `{"items":[],"total":0,"page":2,"page_size":50,"total_pages":0}` |
| Invalid sector validation | `GET /api/v1/public/universities?sector=invalid_sector` | `422` | `{"detail":[{"type":"literal_error","loc":["query","sector"],...}]}` |
| University profile lookup | `GET /api/v1/public/universities/nust` | `404` | `{"error":{"code":"NOT_FOUND","message":"Published university 'nust' not found",...}}` |
| Compare endpoint | `POST /api/v1/public/compare` | `404` | `{"error":{"code":"NOT_FOUND","message":"Published institution '...' not found",...}}` |

**Backend Verdict:** `PublicRepository.list_universities` ([public.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/repositories/public.py#L61-L99)) builds valid parameterized SQL against `published_institutions` (`ILIKE` on `canonical_name`/`short_name` and `city`, exact equality on `sector`, `province_territory`, `institution_type`, plus `ORDER BY` and `LIMIT/OFFSET`). It returns zero results strictly because `published_institutions` has `0` rows.

---

## 2. Frontend Search & Filter Defect Identified (Important Pre-Publication Finding)

While the frontend search/filter UI ([UniversitiesPage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/UniversitiesPage.tsx#L26-L35)) works properly in passing URL parameters and rendering empty/populated states (verified in Stage 14.8 Phase 3 with synthetic fixtures), **code inspection against actual `institutions.province_territory` values in `uniguide_test_6b` uncovered a value mismatch defect**:

| `UniversitiesPage.tsx` `PROVINCE_OPTIONS` Value | Actual DB `institutions.province_territory` Value (Row Count) | Match? |
| :--- | :--- | :---: |
| `'Punjab'` | `'Punjab'` (`105`) | Yes |
| `'Sindh'` | `'Sindh'` (`83`) | Yes |
| `'Balochistan'` | `'Balochistan'` (`12`) | Yes |
| `'Islamabad Capital Territory'` | `'ICT'` (`27`) | **NO** |
| `'Khyber Pakhtunkhwa'` | `'Khyber_Pakhtunkhwa'` (`47`) | **NO** |
| `'Gilgit-Baltistan'` | `'Gilgit_Baltistan'` (`2`) | **NO** |
| `'Azad Jammu & Kashmir'` | `'AJK'` (`9`) | **NO** |

Because `PublicRepository.list_universities` filters with exact equality (`province_territory = :province`), selecting **4 of the 7** province/territory options in `UniversitiesPage.tsx` (`Islamabad Capital Territory`, `Khyber Pakhtunkhwa`, `Gilgit-Baltistan`, `Azad Jammu & Kashmir`) will return **`0` results** even after universities are published, unless `PROVINCE_OPTIONS` values in `UniversitiesPage.tsx` are aligned to `'ICT'`, `'Khyber_Pakhtunkhwa'`, `'Gilgit_Baltistan'`, and `'AJK'` (keeping human-readable `label`s).

---

## 3. Conclusion

1. **Why search currently returns 0 universities:** Exclusively because `published_institutions` has `0` rows (all `285` institutions are `draft`).
2. **Does frontend search itself work?** Yes — URL parameter synchronization, Back/Forward draft input sync, pagination, and `EmptyState` rendering all function correctly.
3. **Additional defect found:** `PROVINCE_OPTIONS` values in [UniversitiesPage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/UniversitiesPage.tsx#L26-L35) do not match `4` of the `7` `province_territory` enum-style strings stored in PostgreSQL (`ICT`, `Khyber_Pakhtunkhwa`, `Gilgit_Baltistan`, `AJK`). Fix this before publishing pilot institutions.
