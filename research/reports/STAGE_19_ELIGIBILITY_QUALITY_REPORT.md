# Stage 19 — Eligibility Evidence Quality Report

**Date:** 2026-12-06  
**Scope:** Existing `182` DB rules + Stage 19 extracted eligibility evidence (`202` institutions).

---

## 1. Readiness for Deterministic Structured Conversion

| Evidence Tier | Count | Readiness for `structured_criteria` |
|---|---:|---|
| **Existing DB `eligibility_rules`** | **182** (`19` institutions) | **`0` populated (`'null'::jsonb`)** — Stage 17.6 proposals await human approval. |
| **Stage 19 Explicit Marks/CGPA/Division** | **36** institutions (+ `CUST`, `GCU`, `Greenwich`, `BKUC` from browser recovery) | **Ready for structured conversion** after human verification (e.g., `Abasyn`, `AWKUM`, `Al-Kawthar`, `CUST`, `GCU`, `Greenwich`, `BKUC`). |
| **Stage 19 Explicit Entry-Test Mentions** | **32** institutions | Mentions `NAT`, `ETEA`, `MDCAT`, `ECAT`, `LAT`, `GAT`, `GRE`, or institutional UPT/aptitude tests. |
| **Stage 19 General / Vague Wording** | **166** institutions | **NOT ready for structured conversion** — preserve raw wording; do not infer thresholds. |

## 2. Key Safety Observations
- **Institution-Wide vs Program-Specific:** Most extracted rules are institution-wide or faculty-wide; program-specific math/biology deficiency rules (e.g., `Al-Kawthar`, `CUST` allowing Pre-Medical in Computing with `2` deficiency courses) are explicitly documented where stated.
- **Conservative Fallback:** Unstructured or vague rules remain `INSUFFICIENT_INFORMATION` / `UNKNOWN` in `EligibilityEvaluator`.
