# Stage 14.8 — Final Product Readiness Audit

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026  
**Final Verdict:** **READY WITH CONDITIONS**

---

## 1. Prioritized Findings Summary (`P0: 1`, `P1: 1`, `P2: 5`, `P3: 3`)

| ID | Severity | Route / Component | Evidence | Impact on Students | Recommended Resolution | Code Change? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `P0-01` | **P0** | Database (`uniguide_test_6b`) | `285` `draft` institutions, `0` published rows across 12 views | Students see empty datasets on real backend until verified records are published | Complete Stage 9D+ corrections, human review, and pilot publication | No (Data/Ops) |
| `P1-01` | **P1** | `router.tsx`, `navigation.ts` (`/methodology`, `/methodology#corrections`, `/career-guide`, `/privacy`, `/contact`) | Routes render `PlaceholderSectionPage` ("Stage 14.1 Foundation Route") | Clicking nav/footer links shows developer placeholder text | Implement real `MethodologyPage` (with `#corrections` anchor), `PrivacyPage`, `ContactPage`, and either `CareerGuidePage` or remove placeholder nav item | **Yes** |
| `P2-01` | **P2** | `ProgramsPage`, `AdmissionsPage`, `FeesPage`, `ScholarshipsPage`, `ComparePage` | `useUniversitiesQuery({ page: 1, page_size: 100 })` | Truncates university dropdowns/lookups once >100 real institutions are published | Paginate or fetch all published pages cleanly (or keep bounded lookup helper) when `total_pages > 1` | **Yes** |
| `P2-02` | **P2** | `router.tsx` / Vite bundle | `dist/assets/index-BHKfay6j.js` is `597.57 kB` (`> 500 kB` Vite warning) | Slower initial mobile load | Add `React.lazy()` + `Suspense` route-level code splitting | **Yes** |
| `P2-03` | **P2** | `HomePage.tsx` | 5 discovery cards omit `/fees` | Students cannot enter `/fees` from Homepage cards | Add `Tuition & Fees` discovery card linking to `/fees` | **Yes** |
| `P2-04` | **P2** | `UniversitiesPage`, `ProgramsPage`, `FeesPage`, `ScholarshipsPage` | `draft*` input state initialized via `useState` without `popstate` sync | Browser Back/Forward can leave text inputs out of sync with URL | Sync `draft*` state when `params` changes | **Yes** |
| `P2-05` | **P2** | `MainLayout.tsx` | No skip-to-content link or `#main-content` target | Keyboard users must tab through 9 nav links on every page | Add accessible `"Skip to main content"` link + `id="main-content"` | **Yes** |
| `P3-01` | **P3** | `Dropdown.tsx`, `Table.tsx` | Unused in any page | Minor dead-code surface | Retain as tested UI primitives or document as foundation primitives | No |
| `P3-02` | **P3** | `src/components/ui/*`, `src/pages/*` | Hardcoded hex colors instead of `var(--color-*)` | Theme updates require multi-file edits | Gradually adopt CSS variables | No |
| `P3-03` | **P3** | `package.json` (`zod`) | `npm audit` advisory `GHSA-mrhx-c7xc-m3w5` (`zod <4.6.6`) | Requires major Zod v4 migration with `@hookform/resolvers` | Track `@hookform/resolvers` Zod v4 support | No |

---

## 2. Recommended Implementation Order (Stage 14.8 Phase 2)

1. Implement real `MethodologyPage` (including `#corrections`), `PrivacyPage`, `ContactPage`, and clean up `/career-guide` (`P1-01`).
2. Add `Tuition & Fees` card on `HomePage.tsx` (`P2-03`), skip-to-content link in `MainLayout.tsx` (`P2-05`), and `popstate` input sync (`P2-04`).
3. Add `React.lazy()` + `Suspense` route splitting (`P2-02`) and full-list university lookup helper (`P2-01`).
4. Run full static, unit, production build, and browser acceptance suite.

*(Estimated remaining frontend polish work: 1 focused implementation & acceptance stage. Real-data launch remains gated by `P0-01` backend publication.)*

**Stopping after Phase 1 for human review.**
