# Stage 16.1 — Root Cause Report (`STAGE_16_1_ROOT_CAUSE_REPORT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 16.1 — Actual UI Verification & Comparison Cards Correction  
**Date:** 2026-12-05  

---

## 1. Investigation Before Editing

1. **Port 3000 Process Check:** `Get-NetTCPConnection -LocalPort 3000` confirmed `node.exe` (`PID 16564`) was serving `C:\Users\USAMA\Desktop\UniGuide- Project\UniGuide_Pakistan_Project\frontend\node_modules\.bin\..\vite\bin\vite.js --port 3000` (single active Vite process, no rogue frontend directory).
2. **Served Source Check:** Direct HTTP checks against `http://localhost:3000/src/styles/tokens.css` and `http://localhost:3000/src/pages/HomePage.tsx` returned `200` with `#14532D` and the white hero (`bg-[#102C35]` absent).

---

## 2. Verified Root Causes

1. **Comparison Page Rendered as `<table>` on Desktop/Tablet:** In Stage 16, [ComparePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/ComparePage.tsx) kept a `<table>` layout for `md:block` (desktop and tablet) and only used cards on `md:hidden` (mobile), rather than rendering each selected university as its own distinct comparison card across all viewports.
2. **82 Hardcoded Old-Palette Hex Classes Remaining Across 10 Pages / 12 Components:** A `Select-String` audit across `frontend/src/**/*.tsx` revealed `82` remaining hardcoded hex values from the pre-Stage 16 navy/teal palette (`#102C35`, `#367E75`, `#E2E8E7`, `#FAFBF9`, `#172A30`, `#64747A`, `#E7F5EF`, `#156247`) in `ProgramDetailPage.tsx` (`17`), `UniversityProfilePage.tsx` (`16`), `AdmissionsPage.tsx` (`15`), `FeesPage.tsx` (`15`), `ComparePage.tsx` (`6`), `ProgramsPage.tsx` (`4`), `UniversitiesPage.tsx` (`3`), `NotFoundPage.tsx` (`3`), `ScholarshipsPage.tsx` (`2`), and `PlaceholderSectionPage.tsx` (`1`), making inner pages still look like the pre-redesign UI.

---

## 3. Resolution

1. Redesigned [ComparePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/ComparePage.tsx) to render a unified, responsive **Comparison Cards Grid** (`[data-testid="compare-cards-grid"]`) across Desktop, Tablet, and Mobile with `0` `<table>` elements.
2. Swept all `22` affected `.tsx` files to replace every remaining old-palette hex color with the Stage 16 white + forest-green (`#14532D`, `#111827`, `#4B5563`, `#E5E7EB`, `#F8FAF9`, `#F0FDF4`, `#166534`) design tokens.
3. Restarted Vite on port `3000` with `--force` to clear any pre-bundled `.vite` dependency cache and verified the live rendered UI in Browser MCP.
