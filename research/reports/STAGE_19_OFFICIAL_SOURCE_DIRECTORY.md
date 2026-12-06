# Stage 19 — Official Source Directory (`265` Institutions)

**Date:** 2026-12-06  
**Retrieval Timestamp:** `2026-12-06`

---

## 1. National Official-Source Accessibility (`N = 265`)
- **Institutions with `official_website_url` in DB:** `264 / 265` (`284 / 285` overall).
- **Accessible Official Sites (`HTTP < 400`):** `227 / 265` (`85.7%`).
- **`SOURCE_UNAVAILABLE` (`38 / 265` = `14.3%`):**
  - Placeholder / malformed URLs in DB: e.g., `Benazir Bhutto Shaheed University of Technology & Skill Development, Khairpur Mirs` (`https://www.under%20process.pk/`).
  - Server misconfiguration / `404`: `Al-Ghazali University` (cPanel default page), `Al-Khair University` (`404` on `/new/`).
  - Cloudflare / WAF `403` to automated HTTP: `Capital University of Science & Technology (CUST)`, `Ghazi University DG Khan`, `Indus Valley School of Art & Architecture` (require headless browser follow-up, just as `AWKUM` succeeded via browser).
  - Connection / Read Timeouts: `Bacha Khan University`, `Aror University`, `GCU Lahore`, `GCU Faisalabad`, `Greenwich University`, `ILMA University`, `ITU Lahore`, `Islamia College Peshawar`, and `25` others.

## 2. Evidence Status Distribution (`N = 265`)
- `VERIFIED_OFFICIAL`: **`177`** (`66.8%`)
- `NEEDS_MANUAL_VERIFICATION`: **`48`** (`18.1%`)
- `SOURCE_UNAVAILABLE`: **`38`** (`14.3%`)
- `CONFLICTING_OFFICIAL_EVIDENCE`: **`2`** (`0.8%` — `AISMS Karachi`, `Al-Karam International Institute`)
