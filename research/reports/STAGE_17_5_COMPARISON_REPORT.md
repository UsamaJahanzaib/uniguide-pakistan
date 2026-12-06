# Stage 17.5 — University Comparison Integration Report

**Date:** 2026-12-05

---

## 1. Comparison Integration Verified
- **Add to Compare (`useCompareSelection`):** Each recommendation card toggles `Add to Compare` -> `Added to Compare` (disabled once selected, capped at `MAX_COMPARE_INSTITUTIONS = 3`).
- **3-Column Aligned Matrix (`/compare`):** Verified in Browser MCP by adding all 3 recommended universities (`Air University`, `COMSATS University, Islamabad`, `National University of Modern Languages`) -> `Compare (3/3)` -> `/compare?institutions=...` rendered 3 parallel aligned columns (`y=518.36px`, widths `313.46px` / `313.46px` / `313.48px`).
- Searchable university picker, expandable attribute groups, and missing-data disclosures remain intact.
