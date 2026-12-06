# Stage 18 — Eligibility Coverage & Reconciliation Status

**Date:** 2026-12-06  
**Source:** Read-only SQL inspection of `eligibility_rules` (`182` rows) and Stage 17.6 manifest.

---

## 1. Current National Eligibility Coverage
- **Institutions with `>= 1` Eligibility Rule:** **`19 / 285` (`6.7%`)**
- **Institutions with `0` Eligibility Rules:** **`266 / 285` (`93.3%`)** (including `Mehran University of Engineering & Technology` from the 20-university cohort, plus all `265` universities without programs).
- **Total `eligibility_rules` Rows:** `182` (`100%` `draft`, `0` published).
- **Structured Criteria Population:**
  - `structured_criteria IS NULL`: `0`
  - `structured_criteria = 'null'::jsonb`: **`182` (`100%`)**
  - Populated structured JSON criteria: **`0` (`0.0%`)**

---

## 2. Rule Distribution Within the `19` Covered Institutions
- `COMSATS University, Islamabad`: `87` rules
- `Karakurum International University`: `49` rules
- Remaining `17` institutions: `1–4` institution-wide or level-wide rules each (`46` rules combined).

---

## 3. Required Work for Full National Launch
1. **Human Approval of Existing `182` Rules:** Review and approve Stage 17.3.1 / Stage 17.6 structured criteria proposals and separate graduate-level wording from undergraduate rules.
2. **Collection for Remaining `266` Institutions:** Extract official eligibility criteria (qualification, subject group, minimum percentage, entry test requirements) from `.edu.pk` admission portals for all active degree-offering universities.
3. **Safety Rule:** Where official eligibility criteria are unavailable, keep `structured_criteria` unpopulated and surface `INSUFFICIENT_INFORMATION` / `UNKNOWN` — never fabricate eligibility.
