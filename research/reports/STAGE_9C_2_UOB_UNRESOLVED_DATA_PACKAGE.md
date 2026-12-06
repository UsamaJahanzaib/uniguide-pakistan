# Stage 9C.2 — UoB Unresolved Data Package (`STAGE_9C_2_UOB_UNRESOLVED_DATA_PACKAGE.md`)

**Verification Baseline:** `2026-12-03`  
**Institution:** University of Balochistan (`2c1ba65d-8149-53e4-b08b-2ec5e86ae049`)  
**Decision:** **HOLD** (Remain unpublished; zero estimated records created)

---

## 1. Documented Evidence Gaps & Blockers

1. **Zero Fee Schedules (`0` DB records):** `fee_schedules = 0`, `fee_components = 0`.
2. **Official Source Retrieval Attempts (`2026-12-03`):**
   - `https://www.uob.edu.pk/`: `ConnectError: WinError 10054` (TLS connection forcibly closed).
   - `https://www.uob.edu.pk/admissions/`, `/fee-structure/`, `/Notification/Admissions.php`: `ConnectTimeout` (SSL handshake timed out).
   - `http://www.uob.edu.pk/Admissions.php`, `/fee-structure/`: `HTTP 200` generic navigation shell with no fee table or active 2026–2027 admission deadlines.
3. **Outdated UGSO Banner (`http://cms.uob.edu.pk/ugso/`, `HTTP 200`):** Displays `"Admissions in BS (4 Years) & Pharm-D/DPT (5 Years) (FALL-2024) are on-going"`.
4. **`Prospectus-AI-26.pdf` (`4` pages, `2.44 MB`, `HTTP 200`):** Covers BS Artificial Intelligence eligibility and quota categories (pages 1–4); contains **no** fee schedule.
5. **Restricted Kharan Campus:** `Kharan (w.e.f. 14-01-2024 to 31-01-2025)` has `hec_recognition_status = 'restricted'` (window expired `2025-01-31`, no renewal observed on `HEC-recognized-Campuses.aspx`).

---

## 2. Additional Official Evidence Required Before Reconsideration

- Accessible official 2026–2027 UoB fee notification/challan schedule (`PKR`) with component breakdown and payment frequency.
- Official 2026–2027 admission notice with explicit opening/closing dates (replacing undated `open` DB rows and stale `FALL-2024` UGSO banner).
- Formal HEC renewal or closure confirmation for `Kharan` campus (`post-2025-01-31`) and `Mastung` sub-campus listing.
