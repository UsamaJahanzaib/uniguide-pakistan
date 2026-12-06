# Stage 14.8 — Accessibility & Responsive Audit

**Project:** UniGuide Pakistan  
**Date:** 4 December 2026

---

## 1. Browser-Verified Findings (Stages 14.1.3 – 14.7)

- **Responsive Viewports (Desktop `1280x800`, Tablet `768x1024`, Mobile `390x844`):**
  - `MainLayout` mobile drawer (`aria-expanded`, `Open/Close navigation menu`), `HomePage`, `UniversitiesPage`, `UniversityProfilePage`, `ProgramsPage`, `ProgramDetailPage`, `AdmissionsPage`, `FeesPage`, `ScholarshipsPage`, and `ComparePage` all passed with `0px` page-wide horizontal overflow and `0` unexpected console errors.
- **Keyboard & Modal Behavior:**
  - Verified `Tab` focus rings (`:focus-visible` `2px solid #367E75`) across desktop header/footer and mobile drawer.
  - Verified `Modal.tsx` (`AdmissionsPage`) `Escape` dismissal, backdrop click dismissal, inside-click non-dismissal, and focus restoration to trigger.
  - Fixed and regression-tested `NotFoundPage.tsx` nested `<a href><button>` defect in Stage 14.1.3.

## 2. Code-Inspection Findings (Not Yet Fixed)

- **`P2-05` Missing Skip-to-Content Link (`MainLayout.tsx:13-85`):** `<main>` lacks an `id="main-content"` target and a `"Skip to main content"` link for keyboard/screen-reader users.
- **Form Labels & Semantic HTML:** `Input`, `Select`, `Breadcrumbs`, `Pagination`, `Tabs`, and `ComparePage` (`<th scope="col">`, `<th scope="row">`) use proper semantic attributes.
- **Color Contrast:** Primary (`#102C35` on `#FFFFFF`), text (`#172A30` on `#F4F6F5`), and semantic badges (`#156247`/`#E7F5EF`, `#8A5A00`/`#FEF6E6`, `#9E2424`/`#FDECEC`) follow `UI_UX_GUIDELINES.md`.
