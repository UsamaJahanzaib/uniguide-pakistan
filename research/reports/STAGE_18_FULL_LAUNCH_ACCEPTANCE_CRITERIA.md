# Stage 18 — Full National Launch Acceptance Criteria

**Date:** 2026-12-06  
**Launch Policy:** Single **Full National Launch** (no partial/pilot public launch).

---

## 1. Mandatory Launch Blockers (Must Be `100%` Met Before Public Launch)

| # | Acceptance Criterion | Current Status |
|---|---|---|
| **1** | Authoritative national institution universe reconciled against live HEC registry (`hec.gov.pk`) | **Partial** (`285` matched to archived `recognised.html`; live 2026 delta check pending) |
| **2** | All in-scope institutions accounted for with `0` silent deletions/duplicates | **Met in Draft** (`285` rows, `0` normalized duplicates) |
| **3** | Every institution has a defensible classification and verification/operational status | **Not Met** (`59` `classification_pending`, `18` `needs_review`, `5` `suspended` need review) |
| **4** | Campus coverage reconciled (`hec_recognition_status` & `operational_status` verified; `0` unresolved main campuses) | **Not Met** (`280` main campuses marked `unverified`; `20` offerings `unresolved_campus`) |
| **5** | Program and campus-level offering coverage collected & reconciled for all active in-scope institutions | **Not Met** (`20 / 285` covered; `265 / 285` have `0` programs/offerings) |
| **6** | Missing information accurately labelled (never fabricated) | **Met in Engine**; needs UI/data completeness labels for uncollected institutions |
| **7** | Eligibility evidence human-reviewed (`structured_criteria` populated where verified; graduate wording isolated) | **Not Met** (`182 / 182` rules have `'null'::jsonb`; `266` institutions have `0` rules) |
| **8** | Admission, fee, and scholarship data has session-aware status & `retrieved_at` provenance | **Not Met** (`18–19 / 285` institutions covered; `266–267` missing) |
| **9** | Admin review UI, active `researcher`/`reviewer`/`admin` accounts, and two-person workflow operational | **Not Met** (`0` active users, `0` `/admin` UI) |
| **10** | All records intended for public visibility have human two-person approval (`publication_state = 'published'`) | **Not Met** (`0 / 285` published) |
| **11** | Search, filters, comparison, and Career Guidance return accurate results across all included institutions | **Not Met in Public Mode** (`0` published records; verified in preview mode for `20` institutions) |
| **12** | Production infrastructure (`Dockerfile`/cloud hosting, managed PG/Redis, HTTPS/TLS, automated backups, monitoring) ready | **Not Met** (local portable dev runtime only) |
| **13** | Full desktop (`1440x900`) and mobile (`390x844`) Browser QA passes against live **published** data | **Partial** (UI/responsive pass verified; published data pass blocked by `0` published rows) |

---

## 2. Ongoing Post-Launch Updates (Non-Blocking After Full Launch)
- Rolling updates to `open`/`closed` admission cycles as universities announce Fall/Spring intakes.
- Annual fee schedule and scholarship amount refreshes.
- Periodic accreditation status syncs with PEC, NCEAC, PMDC, PCP, and HEC.
- Newly chartered universities added via the `/admin` workflow.
