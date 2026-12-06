# Stage 9D.1 — Human Approval & Correction Authorization Workflow (`STAGE_9D_1_APPROVAL_WORKFLOW.md`)

**Date:** 2026-12-03  
**Register:** [STAGE_9D_1_CORRECTION_REVIEW_REGISTER.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_9D_1_CORRECTION_REVIEW_REGISTER.json)

---

## 1. Review & Authorization Rules

1. **Explicit Human Sign-Off Required:** No correction from Stage 9C.2 (`365` entries) may be executed unless its individual `approval_status` in the review register is `APPROVED` with a non-null `reviewer_id` and `review_timestamp`.
2. **Supported Statuses:** `PENDING`, `APPROVED`, `REJECTED`, `NEEDS_MORE_EVIDENCE`, `DEFERRED`.
3. **Non-Mutation Categories:** `RETAIN` (`203`) and `HISTORICAL_ONLY` (`1`) are classified `DEFERRED` (no mutation). `FLAG_FOR_REVIEW` (`130`) and `BLOCKED_BY_MISSING_EVIDENCE` (`4`) are classified `NEEDS_MORE_EVIDENCE`.
4. **Pending Actionable Candidates (`27`):** `24` AKU fee `ADD_CANDIDATE` items and `3` admission `UPDATE_CANDIDATE` items (`KIU Fall 2026`, `NUST PhD Spring 2027`, `UET ADP Fall 2026`) are `PENDING` explicit human approval.
5. **Duplicate & Conflict Prevention:** Unique `correction_id` (`CORR-9C2-0001`..`0365`) and unique `(entity_type, entity_id, field_name)` enforced; immutable `approval_history` array preserved per entry.
