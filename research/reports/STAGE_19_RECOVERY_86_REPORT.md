# Stage 19 — Remaining 86-Institution Recovery Report

**Date:** 2026-12-06  
**Source Artifacts:** [recovery_86_worklist.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/proposals/stage19/recovery_86_worklist.json), [recovery_86_proposals.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/proposals/stage19/recovery_86_proposals.json), [recovery_browser_10.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/proposals/stage19/recovery_browser_10.json)

---

## 1. Recovery Funnel (`N = 86` Institutions Without Programs Post-Batch 27)
- **Initial Split:** `38` `SOURCE_UNAVAILABLE` + `48` `PARTIAL_RESEARCH` / `NEEDS_MANUAL_VERIFICATION` (0 static programs).
- **Method 1 — Automated Multi-Path & Subdomain Recovery (`stage19_recover_86.py`):** Recovered **`16 / 86`** institutions (`280` programs), including `SZABIST (67)`, `Bacha Khan University (40)`, `National Textile University (39)`, `ITU Lahore (30)`, `MAJU (26)`, `University of Rasul (24)`, `GCUF (11)`, `Islamia College Peshawar (10)`, `Rawalpindi Women University (8)`, `AUST (6)`, `GCWU Sialkot (6)`, `UOA Swat (6)`, `GCU Lahore (3)`, `SZABUL (2)`, `Al-Khair (1)`, `UMS (1)`.
- **Method 2 — Headless Browser Recovery (`78b0b7c1-4d41-42d8-8e4c-2c26978c7c99`):** Recovered **`9 / 10`** targeted `403`/timeout universities (`CUST: 51`, `GCU Lahore: 120`, `GCUF: 11 + 8 faculties/PDFs`, `ITU: 19`, `Indus Valley: 7`, `Ghazi University DG Khan: 76`, `Greenwich: 34+`, `ILMA: 24`, `Bacha Khan: 20`); `Islamia College Peshawar` returned Cloudflare `HTTP 522` (`SOURCE_UNAVAILABLE`).
- **Combined Unique Recovery Yield:** **`21 / 86`** institutions recovered (`CUST`, `Indus Valley`, `Ghazi University`, `Greenwich`, `ILMA` added on top of `16` HTTP-recovered).

## 2. Remaining Unresolved (`65 / 285` = `22.8%`)
- **`STILL_SOURCE_UNAVAILABLE`: `21` institutions** (e.g., `Al-Ghazali` cPanel error, `https://www.under%20process.pk/` placeholder, `Islamia College Peshawar` `522`, origin timeouts).
- **`HOMEPAGE_ACCESSIBLE_NO_STATIC_PROGRAMS`: `44` institutions** (JS/SPA portals or PDF-only catalogs requiring browser/OCR extraction).
