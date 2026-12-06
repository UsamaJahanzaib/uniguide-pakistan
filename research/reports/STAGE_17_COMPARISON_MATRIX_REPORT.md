# Stage 17 — Three-University Comparison Matrix Report (`STAGE_17_COMPARISON_MATRIX_REPORT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17 Part 3 — Horizontal 3-University Comparison Matrix  
**Date:** 2026-12-05  

---

## 1. Enforced 3-University Limit

- `MAX_COMPARE_INSTITUTIONS = 3` in [compareContextDef.ts](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/features/compare/compareContextDef.ts#L3).
- `compareSearchSchema` enforces `.max(3)` in [search.ts](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/schemas/search.ts#L60-L62).
- At `3/3` selected, the `Add University` `<select>` and button disable automatically; a 4th UUID in `?institutions=...` is ignored with the notice `"Only up to 3 universities can be compared at once; extra IDs were ignored."`

---

## 2. Horizontal Matrix & 15 Comparison Rows ([ComparePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/ComparePage.tsx))

On Desktop (`>= 1024px`) and Tablet (`>= 768px`, horizontally scrollable), `[data-testid="compare-matrix-table"]` renders a sticky left `Attribute` column alongside **up to 3 parallel university columns** across **5 expandable groups** and **15 rows**:

1. **Identity & Location:** `University Name`, `Location`, `Province` (`formatProvinceTerritory`), `Public / Private Sector`, `Institution Type`.
2. **Recognition & Campuses:** `Recognition Information` (`verification_status`, `operational_status`, `chartered_by`, official website), `Available Campuses` (`campuses` count & list with HEC status).
3. **Programs & Eligibility:** `Available Degree Programs` (`program_counts_by_level` + link to `/programs`), `Degree Duration`, `Eligibility Requirements`, `Entry Test Requirements` (honestly marked `"Information unavailable at university summary level; inspect individual programs."` rather than fabricating values).
4. **Admissions, Fees & Scholarships:** `Admission Status`, `Fee Information` (no fabricated totals), `Scholarships` (`"Information unavailable in comparison summary."` + link to `/scholarships`).
5. **Provenance & Caveats:** `Provenance and Caveats` (`CaveatList` + `ProvenanceNote`).

- **Controls:** `Highlight differences only`, `Expand all`, `Collapse details`, URL `?institutions=...` sync, Back/Forward, and clear-all state.
- **Mobile (`< 768px`):** Renders stacked comparison cards with explicit key-value attribute labels so no comparison data is hidden.
