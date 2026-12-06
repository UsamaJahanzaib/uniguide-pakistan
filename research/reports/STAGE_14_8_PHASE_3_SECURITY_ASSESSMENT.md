# Stage 14.8 Phase 3 — Security & Governance Assessment

**Project:** UniGuide Pakistan  
**Date:** 2026-12-04  

---

## 1. Publication & Authorization Boundary Verification

- **Draft Isolation:** With `285` institutions in `draft` state in `uniguide_test_6b` and `0` rows in all `12` `published_*` database views, every public API endpoint (`/public/universities`, `/public/programs`, `/public/offerings`, `/public/accreditations`, `/public/admissions?scope=all`, `/public/fees?scope=all`, `/public/scholarships`) returned `200` with `items: []` and `total: 0`.
- **Direct Slug / Comparison Guard:** `GET /api/v1/public/universities/nust` and `POST /api/v1/public/compare` returned `404 NOT_FOUND` rather than leaking draft records.
- **Admin Endpoint Protection:** `GET /api/v1/admin/jobs` returned `401 UNAUTHORIZED` without authentication.
- **Input Validation:** `GET /api/v1/public/universities?sector=invalid` returned `422`. Frontend Zod schemas (`programSearchSchema`, `admissionSearchSchema`, `feeSearchSchema`, `scholarshipSearchSchema`, `compareSearchSchema`) enforce strict UUID, enum, length (`max(120)`), and comparison cap (`max(4)`) bounds, verified by `27/27` frontend tests.
- **Production Safeguards:** `M-03` tests confirm production config rejects unset API URLs, localhost targets, and synthetic dev data.

---

## 2. Dependency Advisory Status (`zod`)

- **Installed Versions:** `zod@3.25.76` with `@hookform/resolvers@3.10.0`.
- **Advisory:** `GHSA-mrhx-c7xc-m3w5` (`zod <4.6.6`, fix requires breaking major upgrade to `zod@4.6.7`).
- **Risk Mitigation & Condition:** All frontend Zod schemas bound string lengths and array sizes explicitly, limiting exposure to oversized constrained-collection inputs. Because upgrading `zod` to `4.6.7` is a breaking major change affecting `@hookform/resolvers@3.10.0` and was outside the Phase 3 read-only testing boundary, it remains tracked as a **pre-production dependency upgrade condition**.
