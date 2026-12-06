# Stage 6A — Status & Classification Semantics Matrix

## 1. Exact Reconciliation of Reported Institution Counts (`285` Total)

Verified directly against `research/staging/data/institutions.csv`:

| `operational_status` | `verification_status` | `institution_type` | Count | Public Discovery Disposition |
| :--- | :--- | :--- | ---: | :--- |
| `active` | `official_listed` | `university` | **216** | **Published (Full)** — Active, HEC-listed university |
| `active` | `official_listed` | `classification_pending` | **51** | **Published with Caveat** — Active, HEC-listed HEI; charter type (University vs. DAI) pending |
| `active` | `needs_review` | `university` | **8** | **Suppressed from Default Search** — Unresolved verification (`needs_review`) |
| `active` | `needs_review` | `classification_pending` | **5** | **Suppressed from Default Search** — Unresolved verification + classification pending |
| `suspended` | `needs_review` | `university` | **2** | **Blocked / Warning Only** — Suspended by HEC |
| `suspended` | `needs_review` | `classification_pending` | **3** | **Blocked / Warning Only** — Suspended by HEC |

### How the Reported Totals Overlap
- **`267` Active Official HEIs:** `216` (`university`) + `51` (`classification_pending`) = **`267`**. *(Overlap: `51` of the `59` `classification_pending` institutions are active & official_listed.)*
- **`18` `needs_review` Institutions:** `8` (`active`, `university`) + `5` (`active`, `classification_pending`) + `2` (`suspended`, `university`) + `3` (`suspended`, `classification_pending`) = **`18`**.
- **`5` `suspended` Institutions:** Subset of `18` `needs_review` (`2` `university` + `3` `classification_pending`).
- **`59` `classification_pending` Institutions:** `51` (`active`, `official_listed`) + `5` (`active`, `needs_review`) + `3` (`suspended`, `needs_review`) = **`59`**.

---

## 2. Exact SQL Queries for the Four Independent Institution Dimensions

```sql
-- 1. Official Listing Status
SELECT verification_status, COUNT(*) FROM institutions GROUP BY verification_status;
-- official_listed: 267 | needs_review: 18

-- 2. HEC Recognition Status (via recognition_records for entity_type='institution')
SELECT recognition_status, COUNT(*) FROM recognition_records WHERE entity_type='institution' GROUP BY recognition_status;
-- recognized: 267 | unverified: 13 | suspended: 5

-- 3. Operational Status
SELECT operational_status, COUNT(*) FROM institutions GROUP BY operational_status;
-- active: 280 | suspended: 5

-- 4. Classification Status
SELECT institution_type, COUNT(*) FROM institutions GROUP BY institution_type;
-- university: 226 | classification_pending: 59
```

## 3. Anti-Contradiction Rules for Student-Facing UI
1. Never render `51` `classification_pending` + `official_listed` institutions as *"unrecognized"* — they are **HEC-listed active HEIs** whose `university` vs `dai` label is pending.
2. Never render the `13` `active` + `needs_review` institutions as *"recognized"* or *"suspended"* — their status is **`unverified`**.
3. Never render `265` synthesized main-campus placeholders (`operational_status = 'unknown'`, `hec_recognition_status = 'unverified'`) as *"HEC-recognized campuses"*.
