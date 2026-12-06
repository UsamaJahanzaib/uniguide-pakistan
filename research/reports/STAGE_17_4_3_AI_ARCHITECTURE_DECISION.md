# Stage 17.4.3 — AI Architecture Decision

**Date:** 2026-12-05  
**Decision:** **Deterministic Core First; No External LLM Integration in Stage 17.4.3**

---

## 1. Evaluation
An LLM or ML model is **not** needed—and is actively harmful—for degree matching, geographic filtering, or eligibility gating. The two production bugs were caused by loose SQL token `OR` matching and HQ-vs-campus province substitution, both of which are solved deterministically and auditably by `ProgramMatcher` + strict campus hard filters.

## 2. Approved Future Hybrid Boundary (If Needed Later)
- **Deterministic Core (Mandatory):** Canonical program resolution, campus/city/province hard filters, sector filter, 10-dimension `EligibilityEvaluator`, and versioned scoring (`1.0.0`).
- **Optional Future LLM Layer (Explanation Only):** May summarize results in student-friendly language, **never** overriding hard filters, inventing offerings, inferring eligibility, converting `UNKNOWN` to `SATISFIED`, or reintroducing excluded universities.
