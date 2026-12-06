# Stage 17 — Future Career Guidance Architecture (`STAGE_17_CAREER_GUIDANCE_ARCHITECTURE.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17 Part 4 — Architecture & UI Proposal (Design Only — No Unverified Recommendation Engine Implemented)  
**Date:** 2026-12-05  

---

## 1. Grounding in Existing Database & Public API Contracts

Inspection of `backend/app/models/academics.py`, `STAGE_6A1_PUBLICATION_VIEWS.sql`, and `backend/app/api/v1/public.py` confirms the exact available data dimensions and current coverage gaps:

- **`programs` (`2,621` rows):** `official_title`, `normalized_title`, `level`, `mode`, `discipline_broad`, `discipline_specific`, `duration_years`.
- **`program_offerings` (`3,152` rows):** `campus_id`, `campus_resolution_status` (`verified_main_campus`, `verified_stage1_sub_campus`, `verified_city_site_of_main`, `virtual_online`, `unresolved_campus`).
- **`eligibility_rules` (`182` rows across `20` deep-researched institutions):** `scope_type` (`offering_specific` | `institution_or_level_wide`), `applicant_qualification`, `minimum_marks_percent`, `minimum_grade`, `entry_test_name`, `entry_test_minimum`, `entry_test_weight_percent`, `official_wording`, `structured_criteria` (JSONB), `source_url`, `verification_status`.
- **`admission_cycles` (`61` rows):** `published_current_admissions` (`currently_open` with valid deadline) vs `published_historical_admissions` (`upcoming`, `closed`, `stale_open_claim`, `unknown_undated`, `not_announced_or_stale`).
- **Known Coverage Constraint:** `265 / 285` institutions currently have `0` programs/eligibility rules in the database, and `182` eligibility rules cover only a subset of the `2,621` programs. Therefore, the recommendation engine **must** fail honestly and explain when insufficient verified eligibility data exists rather than guessing or fabricating matches.

---

## 2. Proposed Student Profile Schema

```ts
interface StudentGuidanceProfile {
  qualification: 'FSc' | 'ICS' | 'FA' | 'ICom' | 'A-Level' | 'Other';
  subject_group: string;           // e.g., 'Pre-Engineering', 'Pre-Medical', 'Computer Science', 'General'
  obtained_marks: number;
  total_marks: number;
  calculated_percentage: number;   // derived: (obtained_marks / total_marks) * 100
  preferred_degree_query: string;  // e.g., 'BS Computer Science'
  preferred_sector?: 'public' | 'private';
  preferred_province?: string;     // ICT, Punjab, Sindh, Khyber_Pakhtunkhwa, Balochistan, Gilgit_Baltistan, AJK
  preferred_city?: string;
  entry_test_taken?: string;       // e.g., 'NAT', 'ECAT', 'MDCAT', 'NET', 'None'
  entry_test_score?: number;
}
```

---

## 3. Proposed Recommendation Endpoint & Evaluation Pipeline

**Proposed Endpoint:** `POST /api/v1/public/guidance/recommend` (read-only against `uniguide_public_ro` and `published_*` views; `/api/v1/preview/guidance/recommend` in dev preview).

### Deterministic, Non-Speculative Evaluation Steps

1. **Candidate Program Discovery:** Query `published_programs` + `published_institutions` matching `preferred_degree_query`, `preferred_sector`, `preferred_province`, and `preferred_city`.
2. **Campus Resolution Check:** Join `published_program_offerings` + `published_campuses` to verify whether the program is offered at a resolved, active/recognized campus (`is_campus_unresolved = FALSE`).
3. **Eligibility & Subject Compatibility Check:** Load `published_eligibility_rules` (`offering_specific` preferred over `institution_or_level_wide`):
   - **Meets Minimum Marks:** `calculated_percentage >= minimum_marks_percent` (only when `minimum_marks_percent` is non-null).
   - **Subject / Qualification Compatibility:** Match `qualification` + `subject_group` against `applicant_qualification` and `structured_criteria`.
   - **Unverified / Missing Rules:** If no verified rule exists, mark `eligibility_evaluation = 'insufficient_verified_data'` (never assume eligible!).
4. **Admission & Entry-Test Context:** Attach `published_current_admissions` (`currently_open`) or `published_historical_admissions` status + `entry_test_name` / `entry_test_weight_percent`.
5. **Top-3 Deterministic Selection & Explainability:** Return **up to 3** suitable universities, each accompanied by:
   - `reasons`: explicit list of matched criteria (location, sector, program offered, minimum marks met).
   - `eligibility_status`: `meets_published_minimum` | `below_published_minimum` | `insufficient_verified_data`.
   - `unverified_requirements`: explicit list of missing/unverified fields (e.g., subject-group rule not structured, entry-test minimum not stated).
   - `campus_resolution`: resolved campus name vs. `unresolved_campus` caveat.
   - `admission_snapshot`: current open deadline or historical caveat.
   - `disclaimer`: *"Meeting minimum eligibility allows application; final admission depends on competitive merit lists and seat availability."*
   - If fewer than 1 institution has sufficient verified eligibility data, return `insufficient_data_reason` explaining the gap honestly.

---

## 4. Proposed 6-Step Student UI Flow (`/career-guide`)

1. **Step 1 — Education Profile:** Select qualification (`FSc`, `ICS`, `FA`, `ICom`, `A-Level`, `Other`).
2. **Step 2 — Subject & Marks:** Select subject group; enter obtained & total marks with live `calculated_percentage` (`tabular-nums`).
3. **Step 3 — Desired Degree:** Search/select target degree title or broad discipline.
4. **Step 4 — University Preferences:** Optional public/private sector, province/city, and entry test details.
5. **Step 5 — Three Recommended Universities:** Clean 3-card result showing eligibility match pill, why recommended, unverified caveats, campus resolution, and admission status.
6. **Step 6 — Detailed Recommendation Comparison:** One-click `"Compare These 3 Universities"` deep-linking to `/compare?institutions=id1,id2,id3`.
