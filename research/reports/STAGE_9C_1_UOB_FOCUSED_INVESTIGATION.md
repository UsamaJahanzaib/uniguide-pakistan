# Stage 9C.1 — UoB Focused Investigation (`STAGE_9C_1_UOB_FOCUSED_INVESTIGATION.md`)

**Verification Baseline:** `2026-12-03`  
**Institution:** University of Balochistan (`2c1ba65d-8149-53e4-b08b-2ec5e86ae049`)

---

## 1. Endpoints, Portals & PDFs Tested

| Target URL | Protocol | Status / Error | Retrieved At | Observed Content |
| --- | --- | --- | --- | --- |
| `https://www.uob.edu.pk/` | HTTPS | `ConnectError: WinError 10054` | `2026-12-03T23:06:31+05:00` | Remote host forcibly closed TLS connection |
| `https://www.uob.edu.pk/admissions/`, `/fee-structure/`, `/Notification/Admissions.php` | HTTPS | `ConnectTimeout` (SSL handshake) | `2026-12-03T22:55:55`–`56+05:00` | TLS handshake timed out |
| `http://www.uob.edu.pk/` | HTTP | `HTTP 200` | `2026-12-03T23:06:29+05:00` | Homepage menu lists `Prospectus BS AI 2026`, `2023`, `2022`, `2021`, `Kharan`, `Mastung`, `Pishin`, `Killa Saifullah` campuses; no fee table |
| `http://www.uob.edu.pk/Admissions.php`, `/admissions/`, `/fee-structure/` | HTTP | `HTTP 200` | `2026-12-03T23:06:29`–`34+05:00` | Generic site shell/navigation without 2026–2027 fee schedule or open deadline dates |
| `http://cms.uob.edu.pk/ugso/` | HTTP | `HTTP 200` | `2026-12-03T23:07:07+05:00` | Displays outdated `"Admissions in BS (4 Years) & Pharm-D/DPT (5 Years) (FALL-2024) are on-going"` banner; no 2026–2027 fee schedule |
| `http://www.uob.edu.pk/Prospectus/index.php` | HTTP | `HTTP 200` | `2026-12-03T23:07:07+05:00` | Prospectus directory |
| `http://www.uob.edu.pk/Prospectus/Prospectus-AI-26.pdf` | HTTP | `HTTP 200` (`4` pages, `2.44 MB`) | `2026-12-03T23:07:07+05:00` | Inspected pages 1–4 via `pypdf`: covers BS AI eligibility & quota categories (pages 3–4), **contains no fee schedule** |
| `https://www.hec.gov.pk/english/universities/Pages/Balochistan/University-of-Balochistan.aspx` | HTTPS | `HTTP 200` | `2026-12-03T23:03:10+05:00` | Confirms HEC `Recognised University: Yes`, `Chartered By: Government of Balochistan`, `Campuses: Mian Campus; Kharan` |

---

## 2. Conclusion & Recommendation

- **Fee Data (`0` DB records):** Official 2026–2027 fee schedules remain **`SOURCE_UNAVAILABLE` / `NOT_FOUND_IN_OFFICIAL_SOURCE`** on accessible UoB HTTP pages and `Prospectus-AI-26.pdf`. No estimated fee records were created.
- **Decision:** **MAINTAIN `HOLD / DO NOT PUBLISH`** for University of Balochistan.
