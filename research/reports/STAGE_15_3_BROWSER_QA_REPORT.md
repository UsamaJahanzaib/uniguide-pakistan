# Stage 15.3 — Browser QA Report (`STAGE_15_3_BROWSER_QA_REPORT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.3 Phase 5 — Populated Preview Browser QA  
**Date:** 2026-12-05  

---

## 1. Execution Summary

Browser MCP verification ran against the live **Development Preview** stack (`http://localhost:3000/` -> `http://127.0.0.1:8000/api/v1/preview/*` -> `uniguide_preview_dev`) across two subagent sessions (`a200806d-7ace-4616-a9a7-f9effb8723be` and `9c53d00f-ae1a-4af1-b9fb-49dfd2b3d10c`).

- **Console Errors:** `0`
- **Failed API/Network Requests:** `0`
- **Broken Images:** `0`
- **Horizontal Overflow (Desktop `1280x800`, Tablet `768x1024`, Mobile `390x844`):** `0px`

---

## 2. Route-by-Route Results

| Route / Flow | Viewports Tested | Observed Result | Verdict |
| :--- | :--- | :--- | :---: |
| `/` (Home) | Desktop, Tablet, Mobile | Preview banner visible; clean layout; discovery links functional | **PASS** |
| `/universities` | Desktop, Tablet, Mobile | `285` total institutions; pagination (`page=2`); `q="Quaid-i-Azam"` (`1`); all `7` provinces (`ICT: 27`, `Punjab: 105`, `Sindh: 83`, `Khyber_Pakhtunkhwa: 47`, `Balochistan: 12`, `Gilgit_Baltistan: 2`, `AJK: 9`); `sector="public"` (`165`); clear & reload | **PASS** |
| `/universities/comsats-university-islamabad` | Desktop | Profile + all 6 tabs: `Campuses (7)`, `Programs (111)`, `Accreditations (190)`, `Admissions (6)`, `Fees (28)`, `Scholarships (10)` | **PASS** |
| `/programs` & `/programs/:id` | Desktop, Tablet, Mobile | `2,621` programs; `q="Computer Science"` (`65`); `level="undergraduate"` (`38`); detail page (`BS Computer Science`) shows `Campus Offerings (7)`, `Minimum Eligibility Criteria`, `Professional Accreditation (50)` | **PASS** |
| `/admissions` | Desktop | `current` (`13`), `historical` (`48`), `all` (`61`); badges (`Currently Open`, `Upcoming`, `Stale Open Claim`, `Closed`) | **PASS** |
| `/fees` | Desktop | `current` (`786`), `historical` (`7`), `all` (`793`); `PKR` (`791`), `USD` (`2`) | **PASS** |
| `/scholarships` | Desktop | `226` scholarships; `need_based` (`95`), `merit` (`40`) | **PASS** |
| `/compare` | Desktop, Tablet, Mobile | 2-to-4 comparison, max-4 cap disables add controls, URL `?institutions=...` preserved on reload, responsive table/cards | **PASS** |
| `/methodology`, `/career-guide`, `/privacy`, `/contact`, `/nonexistent-page` | Desktop | All render with preview banner; `/nonexistent-page` renders `404 / Page not found` | **PASS** |

---

## 3. UI/UX Design Observations Logged for Next Stage (Redesign)

1. **Copy Terminology in Preview Mode:** Discovery counters currently say `"published institutions"` / `"published programs"` / `"published fee schedules"` / `"published scholarships"` even when `ENABLE_PREVIEW_MODE=true`. Update label wording in preview mode during the UI/UX stage.
2. **Raw Enum Display (`Khyber_Pakhtunkhwa`, `Gilgit_Baltistan`):** Database underscore strings display verbatim in cards and `/compare` tables; add a display formatter in the UI/UX stage.
3. **Minor Layout Polish:** On `/scholarships`, short titles (e.g., `A.H. Alumni`) place the university link inline next to the title; on Tablet `/compare`, `Clear All` wraps onto 2 lines.
