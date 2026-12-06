# Stage 17.2 — Student Workflow & UI/UX Architecture (`STAGE_17_2_STUDENT_WORKFLOW_UX.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17.2 Part A & E — Guided Student Workflow & Component Architecture  
**Date:** 2026-12-05  

---

## 1. Landing Experience (`/career-guide`)

- **Headline:** `"Find the Right University for Your Future"`
- **Supporting Message:** `"Tell us about your education, marks and career interests. Discover degree programs and universities that match your academic profile."`
- **Primary CTA:** `"Start Career Guidance"` (enters the 8-step wizard; white `#FFFFFF` / `#F8FAF9` surfaces, Forest Green `#14532D` CTA, `#111827` typography).
- **Important Notice:** Clearly states that recommendations evaluate published minimum eligibility and offerings, do not predict merit cutoffs, and do not store personal academic profiles permanently.

---

## 2. Guided 8-Step Student Experience

| Step | Title | Student Inputs & UX | Validation & Governance |
| :---: | :--- | :--- | :--- |
| **1** | **Educational Background** | Select qualification (`FSc Pre-Engineering`, `FSc Pre-Medical`, `ICS`, `FA`, `ICom`, `A-Level`, `DAE`, `Intermediate / HSSC`, `Matriculation`, `Other`). | Disclose which categories have structured vs. text-only/missing rules. |
| **2** | **Academic Record** | Result status (`Completed`, `Awaiting Results`, `Expected Marks`), Subject Group, Obtained Marks, Total Marks, Passing Year, Board (optional). System calculates percentage (`tabular-nums`). | `total_marks > 0`, `0 <= obtained_marks <= total_marks`. Expected/awaiting results flagged `unverified_student_estimate`. |
| **3** | **Degree & Interests** | Search degree title (e.g., `BS Computer Science`) or browse `discipline_broad` + `level`, or select *"I'm unsure — help me explore disciplines"* (separate interest-discovery drawer). | Catalog-backed suggestions only (`programs` table); never implies every university offers every degree. |
| **4** | **University Preferences** | Sector (`Public`, `Private`, `Both`), Preferred Province/Territory, Preferred City, Willingness to Relocate (`Yes`/`No`/`Nearby preferred`). | All optional / skippable; preferences rank eligible candidates and **never** override hard eligibility. |
| **5** | **Additional Requirements** | Entry test taken (`Yes`/`No`), Test Type (`NAT`, `ECAT`, `MDCAT`, `NET`, `University Test`, `Other`), Score (optional). | Skippable; notes that entry-test rules vary by institution and cycle. |
| **6** | **Review Profile** | Clean summary of all inputs with `Edit` links per section + disclaimer that inputs are student-provided and unverified. | Explicit confirmation before calling recommendation endpoint. |
| **7** | **Generate Recommendations** | Loading state -> deterministic evaluation against `Institution -> Campus -> Program Offering -> EligibilityRule -> AdmissionCycle`. | Returns `0`, `1`, `2`, or `3` recommendations (never padded with fake matches). |
| **8** | **Recommendation Results** | Up to 3 `RecommendationCard`s showing all 13 required fields, `"Why this university matches your profile"`, `"What you should verify before applying"`, and `"Compare These Universities"` CTA -> `/compare?institutions=...`. | Preserves `INSUFFICIENT_INFORMATION` / `CONDITIONALLY_ELIGIBLE` / `unresolved_campus` warnings. |

---

## 3. Proposed Frontend Component Hierarchy (`frontend/src/features/career-guidance/`)

- `CareerGuidanceLanding.tsx` (replaces/enhances static `CareerGuidePage.tsx` entry)
- `StudentProfileWizard.tsx` (progress bar, step state, Back/Continue navigation)
- `QualificationStep.tsx`, `AcademicRecordStep.tsx`, `SubjectSelectionStep.tsx` (optional interest helper), `DegreeSelectionStep.tsx`, `UniversityPreferenceStep.tsx`, `EntryTestStep.tsx`, `ProfileReviewStep.tsx`
- `RecommendationResults.tsx`, `RecommendationCard.tsx`, `EligibilityBreakdown.tsx`, `RecommendationExplanation.tsx`, `DataFreshnessNotice.tsx`
