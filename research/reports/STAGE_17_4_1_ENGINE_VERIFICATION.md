# Stage 17.4.1 — Career Engine Implementation Verification

**Files Audited:** [career_guidance.py (Schemas)](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/schemas/career_guidance.py), [eligibility_evaluator.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/eligibility_evaluator.py)

---

## 1. Verification Checklist

| Requirement | Verified Behavior | Status |
| :--- | :--- | :---: |
| **Student profile validation** | `StudentGuidanceProfile` validates `obtained_marks >= 0`, `total_marks > 0`, `obtained_marks <= total_marks`, `preferred_degree_query` length `>= 2`. | **PASS** |
| **Marks & percentage calculation** | Server-side `round((obtained_marks / total_marks) * 100.0, 2)` and `ssc_percentage`. | **PASS** |
| **SSC/HSSC cross-validation** | Requires both `ssc_obtained_marks` and `ssc_total_marks` together and `ssc_obtained_marks <= ssc_total_marks`. | **PASS** |
| **All 10 eligibility dimensions** | Evaluates qualification, subject group, required subjects, min %, SSC, HSSC, entry test, Math deficiency, offering availability, and rule verification/session independently. | **PASS** |
| **`UNKNOWN` handling** | Returns `UNKNOWN` whenever `structured_criteria` is `None` or a required field is absent. Never converts `UNKNOWN` to `SATISFIED`. | **PASS** |
| **Mandatory requirement handling** | `overall_status = "ELIGIBLE"` is reachable **only** when `unmet == []`, `unknown == []`, and `conditional == []`. | **PASS** |
| **`CONDITIONAL` eligibility** | Triggered by `awaiting_results`/`expected_marks`, missing entry test score, pending IBCC equivalence, Math deficiency, or unresolved campus. | **PASS** |
| **Qualification & subject compatibility** | Evaluates `required_qualifications`, `allowed_subject_groups`, `excluded_subject_groups`, and `pre_medical_allowed` strictly from `structured_criteria`. | **PASS** |
| **Entry-test & Math deficiency** | Checks `entry_test_minimum`, session `"waived"` wording, and `deficiency_courses` for `pre_medical`. | **PASS** |
| **Offering/campus & session** | Checks `offering_id`, `campus_id`, `is_campus_unresolved`, and flags multiple `institution_or_level_wide` rules. | **PASS** |

---

## 2. Finding on Unverified Rules
`EligibilityEvaluator` **never** treats missing database information as satisfying a requirement: when `structured_criteria` is `None` (current state of all real DB rows), 6+ dimensions return `UNKNOWN` and `overall_status` resolves to `INSUFFICIENT_INFORMATION`.
