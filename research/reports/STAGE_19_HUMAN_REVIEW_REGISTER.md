# Stage 19 — Unresolved Issues & Human-Review Register

**Date:** 2026-12-06

| Issue ID | Scope / Count | Category | Description & Required Human Action |
|---|---:|---|---|
| **REV-01** | `285` institutions | Publication Gate | `0` published records; `0` active reviewer/admin users; no `/admin` UI. |
| **REV-02** | `182` rules | Eligibility DB | `182 / 182` DB `eligibility_rules` have `'null'::jsonb`; approve Stage 17.6 manifest. |
| **REV-03** | `166` institutions | Eligibility Proposals | Vague/general wording; do not convert to structured JSON without prospectus verification. |
| **REV-04** | `131` + `115` + `379` | Program Dedup/Noise | Filter `131` Stage 19 noise rows; review `115` DB exact dups and `379` potential duplicate groups. |
| **REV-05** | `2` institutions | Conflicting Official | `Al-Karam` (*Institute* vs *University*, `Bhera, Islamabad`); `AISMS` (`2024-25` `<title>` vs `2026-27` heading). |
| **REV-06** | `21` institutions | `SOURCE_UNAVAILABLE` | Unreachable/cPanel/522/placeholder URLs (incl. `Al-Ghazali`, `Islamia College Peshawar`, `under%20process.pk`). |
| **REV-07** | `44` institutions | JS / PDF / Portal | Accessible homepages with `0` static HTML programs; require targeted browser/PDF extraction. |
| **REV-08** | `280` + `20` | Campus Reconciliation | `280` main campuses marked `unverified`; `20` `unresolved_campus` offerings (`UET`, `Riphah`, `PU`, `UAF`). |
| **REV-09** | `59` + `18` + `5` | Institution Flags | `59` `classification_pending`, `18` `needs_review`, `5` `suspended`. |
