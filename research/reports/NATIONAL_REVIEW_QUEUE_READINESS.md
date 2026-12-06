# National Review Queue Readiness (Stage 22)

**Date:** 2026-12-06  
**First Controlled Real-Data Batch:** [review_batch_01.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/proposals/stage22/review_batch_01.json) (`14` proposals across all `7` queues, `schema_validated: true`, `review_status: PENDING_HUMAN_REVIEW`).

---

## 1. Stage 20 & Stage 21 Workflow Verification
- **Lifecycle:** `submitted -> in_review | correction_requested | rejected -> submitted (resubmit) -> in_review -> approved`.
- **Role & Two-Person Enforcement:** `TWO_PERSON_VIOLATION` (`submitted_by != actor`), `SEPARATE_APPROVER_REQUIRED` (`reviewed_by != actor`), `SELECT ... FOR UPDATE` serialization, and append-only `audit_events` + `change_log`.
- **Zero Auto-Publication:** Approved proposals remain in `review_proposals` until explicitly imported and two-person published via `PublicationService`.

## 2. Controlled Review Batch 01 (`14` Proposals Ready for Human Review)

| Queue Category | Proposals in Batch 01 | Institutions / Records Covered | Decision Status |
|---|---:|---|---|
| **1. Institution Identity** | 2 | `Al-Karam International Institute` (rename conflict), `Ali Bin Usman Institute` (Act IV of 2026 DAI) | `PENDING_HUMAN_REVIEW` |
| **2. Campus Review** | 2 | `Al-Kawthar University` (Rashidabad HEC NOC), `UET Lahore` (`9` `unresolved_campus` Model Town P6) | `PENDING_HUMAN_REVIEW` |
| **3. Program & Offerings** | 2 | `Abasyn University` (`65` Peshawar programs), `Ali Institute of Education` (`3` 1-Year PGDs) | `PENDING_HUMAN_REVIEW` |
| **4. Eligibility Criteria** | 2 | `Abasyn University` (`50%`/`60%`/GAT), `Al-Kawthar University` (`50%` + Math/Bio deficiency conditional) | `PENDING_HUMAN_REVIEW` |
| **5. Admissions & Sessions** | 2 | `AWKUM` (`Spring 2027` announced, SSL portal caveat), `CUST` (`Spring 2027` online portal) | `PENDING_HUMAN_REVIEW` |
| **6. Fees & Components** | 2 | `Al-Karam` (`2026` `72,000 PKR` 1st sem), `AISMS Karachi` (`2024-25` vs `2026-27` session conflict) | `PENDING_HUMAN_REVIEW` |
| **7. Scholarships & Aid** | 2 | `Abasyn` (`70%`/`50%`/`30%` waivers), `Al-Kawthar` (`10%–50%` test merit + Qarz-e-Hasna) | `PENDING_HUMAN_REVIEW` |
