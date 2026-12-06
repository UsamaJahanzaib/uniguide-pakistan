# Stage 14.8 Phase 2 — Remaining Issues & Deferred Items

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## 1. Deferred / Residual Items

1. **`P0-01` — Zero Published Database Records (`uniguide_test_6b`):**
   - `285` institutions remain `draft` and all `12` `published_*` views remain empty (`0` rows). Requires Stage 9D+ corrections and human-approved publication outside frontend scope.
2. **`P1-01` Legal/Owner Content Approval (`PrivacyPage.tsx`, `ContactPage.tsx`):**
   - Formal legal entity name, physical address, privacy-officer contact, retention schedule, and official support email/phone require owner/legal approval before public launch.
3. **`P3-01` — Unused Design-System Primitives (`Dropdown.tsx`, `Table.tsx`):**
   - Retained intentionally as documented, tested reusable foundation components.
4. **`P3-02` — Remaining Hardcoded Hex Utilities:**
   - Core layout/feedback primitives (`MainLayout`, `Card`, `States`, plus new pages) now use `tokens.css` variables; remaining pages retain matching palette hex utilities without visual impact.
5. **`P3-03` — Zod Security Advisory (`GHSA-mrhx-c7xc-m3w5`):**
   - Installed: `zod@3.25.76` (direct dependency alongside `@hookform/resolvers@3.10.0`).
   - Official fix: `zod@4.6.7` (breaking major version upgrade; no Zod v3 patch is published).
   - Residual risk: Applies to validation of oversized constrained collections; frontend schemas apply `.max()` limits on user strings (`max(120)`) and arrays (`max(4)`). Recommended action: upgrade `zod` + `@hookform/resolvers` together in a dedicated dependency-upgrade pass once `@hookform/resolvers` v4+ compatibility is verified.
6. **Final Integrated Browser Acceptance Testing:**
   - Deferred to the next stage after human review of Phase 2.
