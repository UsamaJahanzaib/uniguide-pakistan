# Stage 17 — Design Implementation Report (`STAGE_17_DESIGN_IMPLEMENTATION_REPORT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17 — Product Identity, Homepage Redesign & Three-University Comparison  
**Date:** 2026-12-05  

---

## 1. Visual Identity & Homepage Redesign

- **White & Forest-Green Visual System:** Main background `#FFFFFF`, secondary surfaces `#F8FAF9`, primary text `#111827`, secondary text `#4B5563`, borders `#E5E7EB`, and Forest Green (`#14532D` / `#166534`) reserved strictly for primary CTAs, links, active states, and restrained accents.
- **Faisal Mosque Hero Asset ([faisal-mosque-hero.jpg](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/assets/faisal-mosque-hero.jpg)):**
  - Locally bundled, 16:9 wide landscape photorealistic image (`898,550` bytes) of Faisal Mosque in Islamabad with the Margalla Hills in the background, generated via `image-generator` (zero external hotlinking or third-party licensing risk).
  - Light left-side gradient scrim on `sm:`+ (`from-white/95 via-white/78 to-transparent`) for crisp text legibility without dark overlays; stacks cleanly above the text block on mobile (`< 640px`).
- **Homepage Content Hierarchy ([HomePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/HomePage.tsx)):**
  1. Hero (`"Your Future Starts With the Right University."`, `"Find My Best-Fit Universities"`, `"Explore Universities"`) + Quick Lookup Strip
  2. Explore Universities (`/universities`)
  3. Explore Degree Programs (`/programs`)
  4. Compare Universities (`/compare` — 3-university matrix)
  5. Admissions and Eligibility (`/admissions`)
  6. Tuition & Fees and Scholarships (`/fees` & `/scholarships`)
  7. Career Guidance & Best-Fit Discovery (`/career-guide`)

---

## 2. Modified Files

- [faisal-mosque-hero.jpg](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/assets/faisal-mosque-hero.jpg) (new local hero asset)
- [HomePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/HomePage.tsx)
- [compareContextDef.ts](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/features/compare/compareContextDef.ts) (`MAX_COMPARE_INSTITUTIONS = 3`)
- [search.ts](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/schemas/search.ts#L60-L62) (`compareSearchSchema` `.max(3)`)
- [CompareTray.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/components/compare/CompareTray.tsx)
- [ComparePage.tsx](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/src/pages/ComparePage.tsx)
- [stage14_7.test.mjs](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/tests/stage14_7.test.mjs), [stage14_8_phase2.test.mjs](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/tests/stage14_8_phase2.test.mjs), [stage16_ui.test.mjs](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/frontend/tests/stage16_ui.test.mjs)
