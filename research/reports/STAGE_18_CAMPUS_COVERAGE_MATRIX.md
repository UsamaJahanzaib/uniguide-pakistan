# Stage 18 — National Campus Coverage Matrix (`500` Campuses)

**Date:** 2026-12-06  
**Source:** Read-only SQL analysis of `campuses` (`500` rows) across `285` parent institutions.

---

## 1. Campus Coverage Denominator & Distribution
- **Institutions with `>= 1` Campus Record:** `285 / 285` (`100%` — `0` institutions have zero campuses).
- **Total Campus Records:** `500` (`285` main campuses + `215` sub-campuses/sites).
- **Institutions with `>= 1` HEC-`recognized` Campus:** `59 / 285` (`20.7%`).

| `is_main_campus` | `hec_recognition_status` | `operational_status` | Count | Diagnosis & Required Action |
|---|---|---|---:|---|
| `True` (Main) | `unverified` | `unknown` | **260** | **Critical Gap:** Main campuses imported from `recognised.html` without setting `hec_recognition_status = 'recognized'` or `operational_status = 'active'`. Must reconcile against parent institution HEC status. |
| `True` (Main) | `unverified` | `active` | **20** | Main campuses of the 20 deep-collection universities; `hec_recognition_status` still marked `unverified`. |
| `True` (Main) | `suspended` | `unknown` | **5** | Matches the `5` `suspended` parent institutions. Confirm operational status. |
| `False` (Sub) | `recognized` | `active` | **125** | Verified sub-campuses reconciled against HEC `campuses.html`. |
| `False` (Sub) | `not_applicable` | `active` | **34** | City sites / constituent units; confirm naming & parent linkage. |
| `False` (Sub) | `not_applicable` | `upgraded` | **15** | Historical campuses upgraded to independent universities; preserve historical note. |
| `False` (Sub) | `not_applicable` | `merged` | **2** | Historical merged campuses; preserve historical note. |
| `False` (Sub) | `restricted` | `active` | **17** | HEC-restricted sub-campuses; surface clear restriction warning. |
| `False` (Sub) | `restricted` | `unknown` | **8** | Confirm current operational status. |
| `False` (Sub) | `suspended` | `closed` | **14** | Closed/suspended sub-campuses; exclude from active offerings. |

---

## 2. Geographic & Unresolved Offering Campus Gaps
- **`20` Program Offerings** (all within `4` universities: `UET Lahore: 9`, `Riphah International University: 5`, `University of the Punjab: 4`, `University of Agriculture: 2`) still have `campus_resolution_status = 'unresolved_campus'` and require manual campus mapping.
- **265 Universities without Program Offerings:** While all `285` institutions have at least `1` main campus row, sub-campus completeness for the `265` institutions outside the Stage 3–5 cohort must be cross-checked against HEC's `campuses.html` before launch.
