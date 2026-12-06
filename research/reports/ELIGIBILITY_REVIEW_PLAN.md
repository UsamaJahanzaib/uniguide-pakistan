# Eligibility Review Plan (Stage 22)

**Date:** 2026-12-06  
**Scope:** `182` DB `eligibility_rules` (`134` `institution_or_level_wide`, `48` `offering_specific`, all `'null'::jsonb`) + `202` Stage 19 institutions with eligibility evidence.

---

## Structured Conversion & Review Rules
1. **Tier 1 — Existing `182` DB Rules:** Review Stage 17.3.1 / Stage 17.6 proposals (`134` institution/level-wide + `48` offering-specific); isolate graduate-level wording from undergraduate offerings before populating `structured_criteria`.
2. **Tier 2 — Stage 19 Explicit Marks/Entry-Test Evidence (`36+` institutions):** Convert only explicit thresholds (e.g., `Abasyn` `50%`/`60%`/GAT; `AWKUM` `45%`/`60%`/LAT; `Al-Kawthar` `50%` + Math/Bio deficiency conditional; `CUST` `50%`/`45%` + Math deficiency; `GCU` `50%`/`60%`; `Greenwich` `55%` + UPT; `BKUC` `45%`).
3. **Tier 3 — General / Vague Wording (`166` institutions):** Preserve raw official text only; **never fabricate `structured_criteria`** — keep `UNKNOWN` / `INSUFFICIENT_INFORMATION`.
