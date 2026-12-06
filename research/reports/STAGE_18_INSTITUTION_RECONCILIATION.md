# Stage 18 — Institution Reconciliation (`N = 285`)

**Date:** 2026-12-06  
**Source:** Read-only reconciliation of `institutions` table (`uniguide_test_6b`) against `research/evidence/hec/recognised.html` and `detail_pages/`.

---

## 1. Structural Integrity Checks
- **Total Records:** `285` (`directory_index` `1..285`, `0` gaps).
- **Duplicate Normalized Names:** `0` (`DUP_NAMES: []`).
- **Official Source Attribution:** `267 / 285` (`93.7%`) marked `official_listed`; `18 / 285` (`6.3%`) marked `needs_review`.
- **Publication State:** `285 / 285` (`100%`) currently in `draft` (`0` submitted, `0` approved, `0` published).

---

## 2. Institutions Requiring Classification, Review, or Status Action (`69` Flagged)
A total of **`69` institutions** have at least one non-standard flag (`classification_pending`, `needs_review`, or `suspended`):

| Flag Type | Count | Required Reconciliation Action |
|---|---:|---|
| **`classification_pending`** | `59` (`40` private, `19` public) | Verify charter wording from HEC `detail_pages/` and assign `university` vs. `dai` / `institute` classification. |
| **`needs_review`** (`verification_status`) | `18` | Manually verify official listing, website URL, and operational status against HEC registry. |
| **`suspended`** (`operational_status`) | `5` | Confirm HEC suspension/closure status; retain with explicit public warning badge or exclude from active recommendations. |

*(Note: Categories overlap — e.g., an institution can be both `classification_pending` and `needs_review`, yielding `69` distinct flagged institutions.)*

---

## 3. Live HEC Registry Delta Risk
- The `285` records reflect the captured HEC directory snapshot (`recognised.html`, `285` `ParentTobeAppend` entries).
- Before Full National Launch, a **one-time live delta check** against `https://www.hec.gov.pk` is required to capture:
  1. Any universities chartered after the snapshot date.
  2. Any renamed, merged, or upgraded institutions (noting `15` `upgraded` and `2` `merged` entries already tracked in `campuses`).
  3. Any newly suspended or de-recognized institutions.
