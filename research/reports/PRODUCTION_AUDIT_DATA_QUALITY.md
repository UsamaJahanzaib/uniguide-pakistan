# Production Readiness Audit — Data Quality & Governance

**Audit Date:** 2026-12-06  
**Source:** Live read-only SQL inspection of `uniguide_test_6b` / `uniguide_preview_dev` and Stage 17.6 manifest inventory.

---

## 1. Strengths in Current Dataset
- **Official Source Grounding:** `267 / 285` (`93.7%`) institutions have `verification_status = 'official_listed'`; `285` `fact_verifications` records exist.
- **Campus Resolution on Offerings:** `3,118 / 3,152` (`98.9%`) program offerings are mapped to verified campuses (`2,386` `verified_main_campus`, `575` `verified_stage1_sub_campus`, `157` `verified_city_site_of_main`, plus `14` `virtual_online`).
- **Accreditation Depth:** `10,788` accreditation records are captured, including explicit negative/risk statuses (`233` `not_accredited`, `45` `suspended_or_stopped`, `42` `expired`, `38` `fake_unrecognized`, `3` `noc_declined_or_withdrawn`).

---

## 2. Critical Data Quality Gaps

| Gap Area | Observed Count | Production Impact |
|---|---:|---|
| **Unpopulated `structured_criteria` in `eligibility_rules`** | `182 / 182` (`100%` stored as `'null'::jsonb`, `0` populated) | Deterministic evaluator cannot verify structured percentage/subject/entry-test criteria from JSON rules; falls back to conservative `INSUFFICIENT_INFORMATION` / `UNKNOWN` rather than confirming eligibility. |
| **Unverified Campuses** | `280 / 500` (`56.0%`) `hec_recognition_status = 'unverified'` | Over half of campus records lack verified HEC recognition status; `25` are `restricted` and `19` are `suspended`. |
| **Pending Institution Classifications** | `59 / 285` (`20.7%`) `classification_pending` | Nearly one-fifth of institutions lack finalized university/DAI classification. |
| **Institutions Flagged `needs_review`** | `18 / 285` (`6.3%`) | Require manual verification before public release. |
| **Unresolved Offering Campuses** | `20 / 3,152` (`0.6%`) `unresolved_campus` | Campus location cannot be guaranteed for those 20 offerings. |
| **Offering `catalog_status`** | `3,152 / 3,152` (`100%` `NULL`) | No active/archived/discontinued catalog status is populated on offerings. |
| **Limited Admission Cycle Freshness** | `61` total (`24` open, `24` closed, `7` not_announced, `6` announced) | Covers only a fraction of the `285` institutions. |
| **Pending Stage 17.3.1 / 17.6 Human Review** | `182` rules inventoried for human approval | Graduate-level wording on institution/level-wide rules and structured criteria reconciliation remain unapproved by design. |
