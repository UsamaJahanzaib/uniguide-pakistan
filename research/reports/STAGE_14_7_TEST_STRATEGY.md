# Stage 14.7 — Synthetic Testing Strategy

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Isolation Rule:** All synthetic comparison fixtures must run exclusively in an isolated local HTTP fixture server and unit test suite; **never** insert synthetic rows into `uniguide_test_6b` or production.

---

## 1. Unit & Contract Test Cases (`node --test`)

1. `compareSearchSchema` (Zod): validates `institutions` (1–4 UUIDs) and `programs` (0–4 UUIDs), rejects >4 IDs or malformed UUIDs.
2. Selection helper: deduplicates IDs, enforces max 4 cap, preserves URL serialization/deserialization.
3. Fee & governance guards: verifies no total-fee summation, no cross-currency equivalence, and preservation of all caveat codes.

## 2. Isolated Synthetic Browser Test Matrix (`/compare`)

Configure the synthetic HTTP fixture server with **4 synthetic universities** (`U1`, `U2`, `U3`, `U4`) covering all edge cases:
1. **Complete vs. Incomplete Completeness (`U1` vs `U2`):** `U1` has 2 campuses, 12 programs, current PKR fees, open admissions, ongoing scholarships, and dated NCEAC accreditation; `U2` has `0` fees, `0` scholarships, `NO_CURRENT_OPEN_ADMISSIONS`, and `unknown_undated` admission state — verify missing cells show honest `"Not published"` / caveats without negative scoring.
2. **Historical Fees & Different Currencies (`U1` vs `U3`):** `U1` has current `PKR` fees (`2026-2027`); `U3` has historical `USD` fees (`2024-2025`, `HISTORICAL_OR_UNDATED_FEE`) — verify currencies and sessions are displayed separately and never summed or equated.
3. **Different Campus Counts & Unresolved Campus Offerings (`U1` vs `U4`):** `U4` has `1` main campus (`documented_main_campus_parent_hec_listed`) and an unresolved offering (`UNRESOLVED_CAMPUS`) — verify distinct campus recognition labels.
4. **Different Accreditation States:** Dated current (`NCEAC`), undated caution (`ACCREDITATION_UNDATED`), and missing accreditation (`"No published accreditation records"`).
5. **Selection Flows:** Add/remove universities from `/universities` and `/universities/:slug`, reload `/compare?institutions=...`, and verify browser back/forward navigation.
6. **Error & Invalid ID Recovery:** Invalid UUID in URL (`?institutions=bad-id`) -> warning banner + clean reset; `POST /public/compare` returning `404` or `500` -> `ErrorState` with retry/clear-selection action.
7. **Responsive & Accessibility:** Desktop (`1280x800`), Tablet (`768x1024`), and Mobile (`390x844`) with `0` horizontal overflow and `0` console errors.
