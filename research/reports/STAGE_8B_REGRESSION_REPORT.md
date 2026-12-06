# Stage 8B — Stage 8A Regression Report (`STAGE_8B_REGRESSION_REPORT.md`)

**Date:** 2026-12-02  
**Script Executed:** `stage8a_e2e.py`  
**Target Database:** `uniguide_test_6b` (synthetic records only; real imported records preserved and verified after cleanup)  
**Exit Code:** `0`

---

## 1. Purpose

Re-run the complete Stage 8A two-person publication end-to-end test suite against `uniguide_test_6b` after applying Stage 8B hardening (`.with_for_update()` locking, `STALE_REVISION_CONFLICT`, revision rejection endpoint, and `0001` baseline migration fix).

---

## 2. Scenario Results

| Scenario | Observed Results | Status |
| --- | --- | --- |
| **1. Submission** | `create_status: 201`, `initial_state: "submitted"`, `public_detail_pre: 404`, `public_list_pre_total: 0` | **PASS** |
| **2. Two-Person Approval** | `researcher_approve_status: 403`, `reviewer_approve_status: 200`, `approved_state: "approved"`, `approved_by: "d4c1c897-5a9f-4815-87e1-4c4f283cdb72"` | **PASS** |
| **3. Publication** | `publish_status: 200`, `public_list_post_total: 1`, `public_detail_status: 200`, `caveats: ["CLASSIFICATION_PENDING"]`, `provenance_url: "https://hec.gov.pk/stage8a-syn"` | **PASS** |
| **4. Rejection** | `create2_status: 201`, `reviewer_self_approve_status: 403`, `reject_status: 200`, `rejected_state: "rejected"`, `public_detail_rejected_status: 404` | **PASS** |
| **5. Revision Versioning** | `rev_create_status: 201`, `city_while_under_review: "Islamabad"`, `rev_self_approve_status: 403`, `rev_approve_status: 200`, `rev_publish_status: 200`, `city_after_publish: "Lahore"` | **PASS** |
| **6. Negative Controls** | `unauth_submit: 401`, `empty_reason: 422`, `publish_rejected: 409` | **PASS** |

---

## 3. Post-Test Cleanup & Dataset Preservation

- `real_inst_total`: `285`
- `real_inst_draft`: `285`
- `pub_view_after`: `0`
- `public_list_after_total`: `0`
- `audit_events_preserved`: `28`

---

## 4. Verdict

**PASS** — All 6 Stage 8A end-to-end scenarios pass after Stage 8B hardening, synthetic test artifacts are cleaned up, and all `285` real imported institutions remain safely in `draft` with `0` published records.
