# Stage 16.1 — Comparison Cards Report (`STAGE_16_1_COMPARISON_CARDS_REPORT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 16.1 — University Comparison Cards Implementation  
**Date:** 2026-12-05  

---

## 1. Card-Based Architecture ([ComparePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/ComparePage.tsx))

- **2 Universities:** `grid-cols-1 md:grid-cols-2` (`2` columns on desktop/tablet, stacked on mobile).
- **3 Universities:** `grid-cols-1 md:grid-cols-2 xl:grid-cols-3` (`3` columns on desktop, `2` on tablet, stacked on mobile).
- **4 Universities:** `grid-cols-1 md:grid-cols-2` (`2x2` grid on desktop/tablet for readable card widths, stacked `1`-column on mobile).

---

## 2. Per-Card Structure & Features

1. **Card Header:** Sector & institution type pills, prominent University Name linked to `/universities/:slug`, formatted location via `formatProvinceTerritory()`, Official Website link, and `Remove` (`×`) button.
2. **5 Expandable Sections (synced with `Expand all` / `Collapse details`):**
   - `Overview & Recognition` (Chartered by, Operational status, Verification)
   - `Campuses (N)` (Documented/recognized campuses with formatted locations & HEC status)
   - `Academic Programs` (Counts by degree level with `tabular-nums` + catalog caveat)
   - `Admissions & Fees` (Currently open admissions count, current fee schedules count, `Inspect fee schedules` link, no fabricated fee totals)
   - `Provenance & Caveats` (`CaveatList` + `ProvenanceNote`)
3. **Difference Highlighting:** `Highlight differences only` dims identical sections (`opacity-45`) and highlights differing sections with a `#14532D` left accent bar and `Differs` pill.
4. **Preserved Controls:** Max-4 cap, duplicate prevention, URL `?institutions=...` synchronization, Back/Forward, and `404` recovery.
