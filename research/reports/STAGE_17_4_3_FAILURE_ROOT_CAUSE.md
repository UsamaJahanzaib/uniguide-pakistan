# Stage 17.4.3 — Failure Root Cause Analysis

**Date:** 2026-12-05

---

## 1. Reproduced Failure 1: Unrelated Degree (`Bachelor of Design` / `Psychology`)
- **Student Input:** `preferred_degree_query = "Bachelor of Software Engineering"`
- **Before Fix (`reproduce_17_4_3.py`):** Recommendation #3 returned `COMSATS University, Islamabad | Bachelor of Design` (`program_match = 0.1125`).
- **Root Cause:** `CareerGuidanceRepository.fetch_candidates_and_rules` split the query into tokens `["bachelor", "of", "software", "engineering"]` (`len >= 2`) and joined them with SQL `OR` (`p.official_title ILIKE '%bachelor%' OR p.official_title ILIKE '%of%'`) with `LIMIT 250` ordered alphabetically. Any program containing `"Bachelor"` or `"of"` (such as `"Bachelor of Design"` or `"Bachelor of Science in Psychology"`) entered the candidate set and was scored with `0.45 * 0.25 = 0.1125` instead of being excluded.

## 2. Reproduced Failure 2: Wrong Campus City/Province (`COMSATS Abbottabad` for `ICT Islamabad`)
- **Root Cause (3 compounding defects):**
  1. `CareerGuidanceRepository.fetch_candidates_and_rules` selected `i.province_territory` (institution HQ) instead of `c.province_territory` (campus province). In `uniguide_preview_dev`, **371** branch-campus offerings have a campus province different from the HQ province (e.g. `COMSATS Abbottabad` is in `Khyber_Pakhtunkhwa` while COMSATS HQ is in `ICT`).
  2. `StudentGuidanceProfile` and `CareerGuidanceWizard.tsx` defaulted `willing_to_relocate` to `True`, disabling strict geographic filtering.
  3. `RecommendationService.recommend` did not apply `preferred_city` as a hard filter when `willing_to_relocate = False`.
