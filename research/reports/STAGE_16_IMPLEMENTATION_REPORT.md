# Stage 16 — Implementation Report (`STAGE_16_IMPLEMENTATION_REPORT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 16 — Minimal & Clean UI Implementation (Frontend-Only)  
**Date:** 2026-12-05  

---

## 1. Summary

Implemented the approved Minimal & Clean UI Design System (`STAGE_16_DESIGN_SYSTEM_SPEC.md` and `uniguide_minimal_ui_prototype.html`) across the existing React + TypeScript + Tailwind frontend without modifying any backend APIs, database schemas, publication states, or university records.

---

## 2. Modified & Created Files

| File | Summary of Changes |
| :--- | :--- |
| [tokens.css](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/styles/tokens.css) | Switched canvas to `#FFFFFF`, subtle surfaces to `#F8FAF9`, primary accent to Forest Green (`#14532D` / `#166534`), text to `#111827` / `#4B5563`, borders to `#E5E7EB` / `#D1D5DB`, and `1200px` max container. |
| [globals.css](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/styles/globals.css) | Unified display/body typography (`Inter`), forest-green focus ring, and `.tabular-nums` utility. |
| [format.ts](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/utilities/format.ts#L20-L33) | Added `formatProvinceTerritory()` to format `ICT`, `Khyber_Pakhtunkhwa`, `Gilgit_Baltistan`, and `AJK` cleanly without raw underscores. |
| [Button.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/ui/Button.tsx) | Updated primary/outline/ghost variants to `#14532D` forest-green and `whitespace-nowrap` to prevent wrapping on Tablet. |
| [Card.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/ui/Card.tsx) | Refined to crisp `1px` `#E5E7EB` borders and minimal shadows. |
| [Badge.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/ui/Badge.tsx) | Restrained semantic pills (`#F0FDF4`/`#166534`, `#FFFBEB`/`#92400E`, `#FEF2F2`/`#991B1B`, `#F8FAF9`/`#374151`) with `whitespace-nowrap`. |
| [Tabs.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/ui/Tabs.tsx) | Forest-green `#14532D` active tab indicator and `#E5E7EB` divider. |
| [Select.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/ui/Select.tsx) | Consistent `#D1D5DB` border and `#14532D` focus state. |
| [MainLayout.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/layouts/MainLayout.tsx) | Clean white `64px` sticky header, `#F0FDF4`/`#14532D` active nav state, `1200px` main container, persistent preview banner, and minimal `#F8FAF9` footer. |
| [HomePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/HomePage.tsx) | Replaced dark hero box with a calm white hero, forest-green search CTA, quick-filter chips, 6-card exploration grid, and restrained governance section. |
| [UniversitiesPage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/UniversitiesPage.tsx) | Added `formatProvinceTerritory()` and preview-aware count label (`institutions (preview)`). |
| [UniversityProfilePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/UniversityProfilePage.tsx) | Applied `formatProvinceTerritory()` and `#14532D` accents across profile header and campus cards. |
| [ProgramsPage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/ProgramsPage.tsx) | Applied `formatProvinceTerritory()` and preview-aware count label (`programs (preview)`). |
| [ScholarshipsPage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/ScholarshipsPage.tsx) | Fixed inline title/university link layout (`flex` instead of `inline-flex`) and preview-aware count label. |
| [ComparePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/ComparePage.tsx#L320-L660) | Implemented expandable grouped sections (`Overview & Recognition`, `Campuses & Footprint`, `Academic Programs by Level`, `Admissions Snapshot`, `Tuition & Fee Schedules`, `Provenance & Caveats`), `Highlight differences only` toggle, `Expand all` / `Collapse details` controls, `#14532D` difference left-border indicator, and `formatProvinceTerritory()`. |
| [stage16_ui.test.mjs](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/tests/stage16_ui.test.mjs) | Added 4 Stage 16 unit tests verifying tokens, `formatProvinceTerritory()`, `ComparePage` features, and `HomePage` white hero. |
