# Stage 15.2 — Province Filter Fix (`STAGE_15_2_PROVINCE_FILTER_FIX.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.2 — Controlled Publication Workflow Readiness & Province Filter Fix  
**Date:** 2026-12-05  

---

## 1. Root Cause & Verified Database Contract

Inspection of `uniguide_test_6b` (`institutions.province_territory`) and [public.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/repositories/public.py#L81-L83) (`where.append("province_territory = :province")`) confirmed the exact 7 stored values:

| Frontend Label | Previous Value (Incorrect) | Canonical Backend/DB Value (Row Count) |
| :--- | :--- | :--- |
| `Islamabad Capital Territory` | `Islamabad Capital Territory` | `ICT` (`27`) |
| `Punjab` | `Punjab` | `Punjab` (`105`) |
| `Sindh` | `Sindh` | `Sindh` (`83`) |
| `Khyber Pakhtunkhwa` | `Khyber Pakhtunkhwa` | `Khyber_Pakhtunkhwa` (`47`) |
| `Balochistan` | `Balochistan` | `Balochistan` (`12`) |
| `Gilgit-Baltistan` | `Gilgit-Baltistan` | `Gilgit_Baltistan` (`2`) |
| `Azad Jammu & Kashmir` | `Azad Jammu & Kashmir` | `AJK` (`9`) |

---

## 2. Files Changed

1. **[UniversitiesPage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/UniversitiesPage.tsx#L26-L35):** Updated `PROVINCE_OPTIONS` `value` fields for `ICT`, `Khyber_Pakhtunkhwa`, `Gilgit_Baltistan`, and `AJK` while preserving all human-readable `label`s, URL synchronization (`setSearchParams(next)`), clear-filter behavior, pagination, and sorting.
2. **[stage15_2_province_filter.test.mjs](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/tests/stage15_2_province_filter.test.mjs):** Added automated regression tests verifying `PROVINCE_OPTIONS` values and `universitySearchSchema` acceptance of all 7 canonical backend values.

---

## 3. Verification Summary

- **Unit Tests:** `2/2` new Stage 15.2 tests passed (within `29/29` total frontend tests).
- **Browser MCP Verification (`4f2d7de9-b7b3-4380-9d31-b1ca3adeeeda`, 7-province synthetic fixture):**
  - Initial load rendered `7` universities (`HTTP 200`).
  - Selecting each of the 7 options (`ICT`, `Punjab`, `Sindh`, `Khyber_Pakhtunkhwa`, `Balochistan`, `Gilgit_Baltistan`, `AJK`) updated `?province=<value>`, sent `GET /api/v1/public/universities?province=<value>&sort=canonical_name&page=1&page_size=12` (`HTTP 200`), and rendered the `1` matching institution card.
  - `page.reload()` on `?province=AJK` preserved the URL, `#uni-filter-province` selection (`AJK`), and `AJK University of Bhimber` card.
  - Selecting `""` (`All provinces / territories`) removed `province` from the URL and restored all `7` institutions.
  - `0` console errors and `0` failed network requests observed.
  - *Note on History Navigation:* `UniversitiesPage.tsx` calls `setSearchParams(next)` (line 101), which pushes entries in React Router; in the isolated browser subagent test sequence after `page.reload()`, `goBack()` returned to `/universities` rather than `?province=AJK` (noted in [STAGE_15_2_TEST_RESULTS.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_15_2_TEST_RESULTS.md)).
