# Stage 17.1 — Compare Searchable Selector Report (`STAGE_17_1_COMPARE_SELECTOR_REPORT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17.1 Part 2 — Searchable University Picker & Staging  
**Date:** 2026-12-05  

---

## 1. Changes Implemented ([ComparePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/ComparePage.tsx))

1. **Searchable Combobox Picker (`#compare-search-university`):**
   - Replaced the oversized native `<select>` with an accessible combobox (`role="combobox"`, `aria-autocomplete="list"`, `aria-controls="compare-university-listbox"`, `placeholder="Search for a university by name..."`).
   - Filters real API-returned universities by `canonical_name`, `short_name`, and `city`.
   - Supports keyboard navigation (`ArrowDown`, `ArrowUp`, `Enter` to select, `Escape` to close), loading state, `"No matching universities found."` empty state, duplicate prevention, and `Selected` indicators.
2. **Staging & `Selected Universities (X/3)`:**
   - Displays `Selected Universities (0/3)` through `(3/3)` as compact removable chips (`×` button + `Clear All`).
   - Enforces the strict 3-university cap (4th addition shows `"You can compare up to 3 universities at a time."`).
3. **Prominent `"Compare Universities"` Button:**
   - Disabled until `stagedIds.length === 3` with helper text `"Select three universities to start comparing."`
   - Clicking `Compare Universities` updates `?institutions=...` and renders the 3-column horizontal comparison matrix (`[data-testid="compare-matrix-table"]`), preserving reload and Back/Forward behavior.
