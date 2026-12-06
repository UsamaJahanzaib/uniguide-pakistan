# Stage 17.4 — Data Governance Report

**Date:** 2026-12-05

---

## 1. Unapproved Corrections & `UNKNOWN` Safety
- **Zero unapproved Stage 17.3.1 corrections applied:** Neither `STAGE_17_3_1_CORRECTION_MANIFEST.json` nor `STAGE_17_3_STRUCTURED_CRITERIA_MANIFEST.json` is imported or read by the runtime engine.
- **No silent assumptions:** When `eligibility_rules.structured_criteria` is `NULL` (current state of all DB rows), `EligibilityEvaluator` marks qualification, subject group, required subjects, SSC, and Math deficiency dimensions as `UNKNOWN` and resolves `overall_status = "INSUFFICIENT_INFORMATION"` (never `ELIGIBLE`).
- **Provenance preserved:** Every evaluation item preserves `rule_id`, `scope_type`, `academic_session`, `official_wording`, `source_url`, and `retrieved_at`.

---

## 2. Production vs Preview Isolation & Privacy
- Production `/api/v1/public/career-guidance/*` binds strictly to `get_public_db` and `published_*` views (returning `0` draft records when `0` institutions are published).
- Preview `/api/v1/preview/career-guidance/*` binds to `get_preview_db` and `preview_*` views, is disabled when `APP_ENV == "production"`, and sets `is_preview_data: true`, `data_visibility_scope: "preview"`, and an explicit `DEVELOPMENT PREVIEW DATA` notice.
- Student profiles (`StudentGuidanceProfile`) are evaluated transiently in memory and **never** persisted to PostgreSQL or logs.
