# Stage 14.4 — Integration Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## 1. Integration Coverage

- **Real FastAPI + `uniguide_test_6b` Contract Verified (Stage 14.3):** `GET /api/v1/public/programs`, `/offerings`, `/accreditations`, and `404` error envelopes verified against the live FastAPI backend (`0` published records; `285` draft institutions preserved).
- **Populated Synthetic Fixture Browser Integration (Stage 14.4):** Verified `/programs` (14 synthetic programs, pagination Page 1 -> Page 2, `level=master` filter, empty state, 500 error state, invalid UUID recovery) and `/programs/33333333-3333-4333-8333-333333333301` (resolved vs `UNRESOLVED_CAMPUS` offering, `verified` eligibility rules, `NCEAC` dated vs `PEC` `ACCREDITATION_UNDATED` accreditation, and 404 unknown program) in a real browser (`b7f1f8c7-a292-419e-bc82-abfd0c8f33e4`).
- **Governance:** Zero synthetic rows inserted into `uniguide_test_6b`; zero draft records published.
