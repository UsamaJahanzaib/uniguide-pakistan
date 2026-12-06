# Stage 17.2 — Implementation Roadmap (`STAGE_17_2_IMPLEMENTATION_ROADMAP.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17.2 — Phased Implementation Plan  
**Date:** 2026-12-05  

---

## Milestone 1 — Structured Eligibility Enrichment & Pilot Publication (Data Prerequisite)
- Populate `eligibility_rules.structured_criteria` JSONB (`required_qualifications`, `allowed_subject_groups`, `excluded_subject_groups`, `equivalence_required`) for the `5` clean pilot institutions (`QAU`, `FAST-NUCES`, `COMSATS`, `UAF`, `UCP`) from their existing `official_wording` / `applicant_qualification` sources.
- Publish the `5` pilot institutions + verified child records via Stage 8–9 two-person review.

## Milestone 2 — Backend Recommendation Engine & API (`backend/`)
- Implement `CareerGuidanceService` (`CandidateGenerator`, `EligibilityEvaluator`, `SubjectCompatibilityEvaluator`, `PreferenceRanker v1.0.0`, `ExplainabilityBuilder`).
- Add Pydantic v2 schemas and `/api/v1/public/career-guidance/*` + `/api/v1/preview/career-guidance/*` endpoints.
- Add full unit + integration test suite covering all `20` evaluation cases.

## Milestone 3 — Frontend Guided Wizard & Results (`frontend/`)
- Build `StudentProfileWizard` (Steps 1–6) + `RecommendationResults` (up to 3 cards with `"Why this university matches your profile"`, `"What you should verify before applying"`, and `"Compare These Universities"` -> `/compare?institutions=...`).
- Run TypeScript, ESLint, Vite build, unit tests, and Browser MCP QA across Desktop, Tablet, and Mobile.
