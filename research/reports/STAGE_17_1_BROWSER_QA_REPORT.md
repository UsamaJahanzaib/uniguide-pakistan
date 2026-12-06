# Stage 17.1 — Browser QA Report (`STAGE_17_1_BROWSER_QA_REPORT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 17.1 Part 5 — Browser MCP Verification  
**Date:** 2026-12-05  
**Subagent Session:** `79a9d1bf-4513-4eea-a425-f56a2a59e54c`  
**Latest Screenshot:** `C:/Users/USAMA/.gemini/antigravity/brain/8ff490eb-061a-4af9-b2dd-9f8443505a05/browser_evidence/79a9d1bf-4513-4eea-a425-f56a2a59e54c/final_step_32.png`

---

## 1. Universities Directory (`/universities`, Desktop `1280x800`)

- **Search-first UI & Debounced Search:** `"Quaid-i-Azam"` updated URL to `?q=Quaid-i-Azam` (`1` result); `"ZzzNoUni999"` rendered empty state; `Clear filters` restored `285` institutions — **PASS**
- **Quick Sector Chips:** `Public` (`165`), `Private` (`120`), `All Universities` (`285`) — **PASS**
- **More Filters & Sort:** Opened `More Filters`; `Province="Punjab"` + `City="Lahore"` returned `43` results; compact `Sort` near results heading worked — **PASS**
- **Pagination, Reload & History:** Page `2` (`Ali Institute of Education`), `reload()` preserved page `2`, `goBack()` returned to page `1`, `goForward()` returned to page `2` — **PASS**

---

## 2. Compare Searchable Selector (`/compare`, Desktop `1280x800`)

- **Initial `0/3` & No-Match Search:** `Selected Universities (0/3)`, disabled `Compare Universities` button with `"Select three universities to start comparing."`, `"ZzzNoUni999"` -> `"No matching universities found."` — **PASS**
- **Keyboard Selection & 1st–3rd Additions:** `ArrowDown` + `Enter` selected `"Quaid-i-Azam"` (`1/3`), added `"COMSATS"` (`2/3`), added `"University of Agriculture"` (`3/3`, enabling `Compare Universities`) — **PASS**
- **Duplicate & 4th Rejection:** Duplicate `"Quaid-i-Azam"` showed `"That university is already selected for comparison."`; 4th `"Central Punjab"` showed `"You can compare up to 3 universities at a time."` — **PASS**
- **3-Column Matrix & Replacement:** Clicking `Compare Universities` rendered 3 parallel columns; removing 1 chip and adding `University of Central Punjab` updated the 3-column matrix cleanly — **PASS**

---

## 3. Responsive & Health Checks

- **Tablet (`768x1024`) & Mobile (`390x844`):** `0px` horizontal overflow on `/universities` and `/compare`; suggestions, `More Filters`, chips, `Compare Universities` button, and mobile comparison cards remained readable and usable — **PASS**
- **Console / Network:** `0` console errors, `0` failed network requests — **PASS**
