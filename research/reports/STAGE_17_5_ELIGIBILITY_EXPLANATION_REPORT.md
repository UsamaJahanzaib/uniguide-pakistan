# Stage 17.5 — Eligibility Explanation Report

**Date:** 2026-12-05  
**Component:** [CareerGuidanceResults.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/career/CareerGuidanceResults.tsx)

---

## 1. 10-Dimension Eligibility Table
Each recommendation card provides an expandable **Detailed Eligibility Breakdown (10 Dimensions Evaluated)** table rendering directly from backend `dimension_checks[]` (zero eligibility logic duplicated in React):
- Columns: `Requirement`, `Your Info`, `Status` (`SATISFIED`, `NOT_SATISFIED`, `UNKNOWN`, `NOT_APPLICABLE`, `CONDITIONAL`), and `Documented Explanation`.
- Summary buckets (`Satisfied`, `Unknown / Unverified`, `Conditional / Remedial`, `Not Satisfied`) appear above the table for quick scanning.
- **`UNKNOWN` Safety:** `UNKNOWN` never converts to `SATISFIED`; unpopulated `structured_criteria` displays `INSUFFICIENT INFORMATION (UNVERIFIED)`.
- **Known Catalog Limitation:** Where an institution has multiple `institution_or_level_wide` rules without `offering_id` (e.g., MPhil/GAT rules alongside BS rules at Air University or QAU), `select_applicable_rule` may surface a graduate rule's wording or `NULL` percentage until Stage 17.3.1 program-scoped `structured_criteria` are approved.
