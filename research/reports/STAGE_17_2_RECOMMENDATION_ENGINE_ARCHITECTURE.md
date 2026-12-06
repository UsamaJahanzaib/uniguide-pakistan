# Stage 17.2 — Recommendation Engine Architecture (`STAGE_17_2_RECOMMENDATION_ENGINE_ARCHITECTURE.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17.2 Part B & F — Deterministic Recommendation Engine  
**Date:** 2026-12-05  

---

## 1. Pipeline Overview (Deterministic, Reproducible, Non-Speculative)

`StudentProfile -> Candidate Generation -> Hard Eligibility Gate -> Subject Compatibility -> Weighted Preference Ranking (v1.0) -> Explainability & Caveat Assembly -> Top <= 3 Results`

---

## 2. Stage 1 — Candidate Generation

Query `Institution -> Campus -> Program Offering -> Program`:
- Enforce active visibility policy (`published_*` in production; `preview_*` only when preview mode is explicitly enabled).
- Match `programs` by `preferred_degree_query` / `discipline_broad` / `level`.
- Require an explicit `program_offerings` row; preserve `campus_id = NULL` (`is_campus_unresolved = TRUE`) with warning rather than inventing a campus.

---

## 3. Stage 2 — Hard Eligibility Gate (Runs BEFORE Ranking)

Evaluate `eligibility_rules` (`offering_specific` takes precedence over `institution_or_level_wide`):

| Outcome | Condition | Included in Top 3? |
| :--- | :--- | :---: |
| `ELIGIBLE` | `minimum_marks_percent` met AND structured subject rule satisfied AND no mandatory entry-test blocker | Yes |
| `CONDITIONALLY_ELIGIBLE` | Academic minimum met (or awaiting results), but mandatory entry test / equivalence / interview applies | Yes (with explicit condition) |
| `INSUFFICIENT_INFORMATION` | `minimum_marks_percent IS NULL` OR `structured_criteria` unpopulated OR `0` eligibility rules for program | Yes only as fallback with explicit `"Requirements unverified"` warning; ranked below verified `ELIGIBLE` |
| `NEEDS_MANUAL_VERIFICATION` | Conflicting `offering_specific` vs. `institution_or_level_wide` rules or ambiguous equivalence | Flagged for manual verification |
| `INELIGIBLE` | `calculated_percentage < minimum_marks_percent` OR subject group explicitly excluded | **Excluded** from recommended matches |

---

## 4. Stage 3 — Subject Compatibility Evaluator

- Reads structured rules (proposed `structured_criteria` JSONB schema: `required_qualifications[]`, `allowed_subject_groups[]`, `excluded_subject_groups[]`, `alternative_pathways[]`, `equivalence_required`).
- Never hardcodes national assumptions (e.g., FSc Pre-Medical -> BS CS is allowed **only** where an institution's verified rule explicitly permits it).
- When `structured_criteria` is empty (current state of `182` DB rows), outputs `subject_compatibility = "unverified_text_only"` and displays `official_wording` verbatim.

---

## 5. Stage 4 — Transparent Preference Ranking (`scoring_version = "1.0.0"`)

Only non-`INELIGIBLE` candidates enter ranking. **Unknown fields receive `0` points (never a full score).**

| Factor | Weight | Normalization & Missing-Data Rule |
| :--- | :---: | :--- |
| Eligibility & Evidence Tier | `0.35` | `ELIGIBLE = 1.0`, `CONDITIONALLY_ELIGIBLE = 0.75`, `INSUFFICIENT_INFORMATION = 0.30` |
| Program & Discipline Match | `0.25` | Exact title match = `1.0`, normalized keyword match = `0.75`, broad discipline = `0.45` |
| Location / Relocation Match | `0.20` | Exact city = `1.0`, same province = `0.70`, other province (if willing to relocate) = `0.40`, `0.0` if not willing |
| Sector Preference Match | `0.10` | Matches `public`/`private` or `both` = `1.0`; mismatch = `0.0` |
| Admission & Data Freshness | `0.10` | `currently_open` = `1.0`, `upcoming` = `0.70`, `closed`/`unknown` = `0.25` |

- **Tie-Breaking:** (1) Higher eligibility tier, (2) resolved campus (`is_campus_unresolved = FALSE`), (3) lexicographical `canonical_name` (deterministic).
- **Output Cap:** Slice top `3` (`0`, `1`, `2`, or `3` — never fabricate a 3rd if fewer qualify).
