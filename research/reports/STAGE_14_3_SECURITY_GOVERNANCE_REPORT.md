# Stage 14.3 — Security and Governance Report

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Status:** **PASS**

---

## 1. Verified Controls

1. **Public Read-Only Database Role (`uniguide_public_ro`):**
   - Verified directly against `uniguide_test_6b`: `uniguide_app` executing `SET LOCAL ROLE uniguide_public_ro` can query `published_institutions` (`0` rows) and is denied (`InsufficientPrivilege`) on base table `institutions`.
2. **Draft Isolation:**
   - All `285` institutions remained `draft` and all `12` `published_*` views remained empty (`0` rows) before and after all Stage 14.3 browser and API tests.
   - Querying `/api/v1/public/universities?q=NUST` and `/api/v1/public/universities/nust` returned empty/`404` respectively.
3. **Admin Endpoint Protection:**
   - Unauthenticated `GET /api/v1/admin/jobs` returned `401 UNAUTHORIZED`.
   - `Select-String` across `frontend/src/pages/*.tsx` confirmed zero references to `adminApi` in public pages.
4. **Bundle Secret Scan:**
   - `Select-String` across `frontend/dist/assets/*.js` found zero matches for `uniguide_app`, `postgresql://`, `jwt_secret`, or `change_me_local_only`.
