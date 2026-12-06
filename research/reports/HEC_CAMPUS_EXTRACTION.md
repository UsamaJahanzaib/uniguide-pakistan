# HEC Recognized Campuses Extraction Report (Stage 1 — Workstream B)

**Date:** 27 November 2026 (`+05:00`)  
**Primary Official Source:** [https://www.hec.gov.pk/english/universities/Pages/DAIs/HEC-recognized-Campuses.aspx](https://www.hec.gov.pk/english/universities/Pages/DAIs/HEC-recognized-Campuses.aspx)  
**Additional Source Checked on Page:** SharePoint REST endpoint `https://www.hec.gov.pk/english/universities/_api/web/lists/getByTitle('RecognizedCampuses')/items` (backs Table 3 lookup widget on the same page)

**Status:** Extracted & Normalized (`NEEDS_REVIEW` — stopped for Stage 1 review)

---

## 1. Retrieval Timestamps & Evidence Inventory

| Artifact | Source | Retrieved At (`+05:00`) | Size (bytes) | SHA-256 |
|---|---|---|---:|---|
| `research/evidence/hec/campuses_browser_final.png` | Live browser view | `2026-11-27T15:55:41+05:00` | 157,792 | `BF5EE958A615FCB924B2B91D79B5977175D3EFE047589E6BD303396434B45278` |
| `research/evidence/hec/campuses.html` | `HEC-recognized-Campuses.aspx` | `2026-11-27T15:53:22+05:00` | 134,825 | `C6BF221A88E46EAF5A7F201D25942D90126512FFFB12AA0F3761F33CC950B28B` |
| `research/evidence/hec/recognized_campuses_api.json` | `RecognizedCampuses` API | `2026-11-27T15:58:48+05:00` | 10,225 | — |

---

## 2. Page Structure, Displayed Counts & Arithmetic Reconciliation

The live page displays **three HTML tables** and a contradictory summary header:
- **Page Lead-in Summary:** `Total No. of Campuses (Both Public and Private) = 96+55=151`
- **Table 1 Banner (Public Sector):** `CAMPUSES OF PUBLIC SECTOR UNIVERSITIES/DEGREE AWsARDING INSTITUTIONS Total: 96` (61 `<tr>` rows across 6 sections: Federal Territory, Punjab, Sindh, Khyber Pakhtunkhwa, Balochistan, Azad Jammu & Kashmir; **49** parent institution rows)
- **Table 2 Banner (Private Sector):** `CAMPUSES OF PRIVATE SECTOR UNIVERSITIES/DEGREE AWARDING INSTITUTES Total: 54` (30 `<tr>` rows; **28** parent institution rows)
- **Table 3 (`#PCDTable`):** Interactive filter table populated from SharePoint list `RecognizedCampuses` — **0** rows initially, and the underlying API contains only **3 stale test items from Jan 2022** with corrupted fields (e.g., NUML tagged as Private/Lahore, University of Karachi tagged as Engineering). **Do not use Table 3 as an authoritative source.**

### Exact Reconciliation: Displayed `96 + 55 = 151` / `96 + 54 = 150` vs. Extracted `215` Entries

Every single item listed in Column 3 of Table 1 and Table 2 was extracted without dropping non-campus, upgraded, merged, or stopped entries (total **215** structured rows):

| Category (`hec_entry_category`) | Public Table | Private Table | Combined | Notes |
|---|---:|---:|---:|---|
| `campus` (standard, restricted, or date-bound campuses) | **97** | **53** | **150** | Compare with HEC banners `96` (Public) and `54` (Private) = `150` (and headline `96+55=151`) |
| `study_center` | 15 | 0 | 15 | Virtual University of Pakistan (Study Centers) |
| `student_support_center` | 0 | 19 | 19 | Sarhad University Distance Education SSCs (ICT & KP) |
| `upgraded_to_university` | 13 | 2 | 15 | Former campuses upgraded to independent universities (kept for provenance, `not_applicable` as campuses) |
| `closed_or_stopped` | 7 | 7 | 14 | Admissions stopped/banned/discontinued or operations permanently shut down |
| `merged` | 1 | 1 | 2 | LCWU Jhang merged into Univ. of Jhang; KIET City/North Nazimabad merged into Main Campus |
| **Total Extracted Entries** | **133** | **82** | **215** | **100% of all entries in Table 1 + Table 2** |

### Why HEC's Displayed Counts (`96`, `54`, `55`, `151`) Differ Internally and From `150`
1. **Headline vs. Table 2 self-contradiction:** The page lead-in states `96+55=151`, whereas Table 2's own header states `Total: 54` (`96 + 54 = 150`).
2. **Public `97` vs. `96`:** Our structured parse counts `97` non-upgraded/non-closed/non-study-center campus rows in Table 1, **which includes `Al-Kawthar University, Karachi` (`Rashidabad, District Tando Allahyar`)** placed at Punjab S.No 14 (likely added without updating the `Total: 96` banner, or reflecting the 2 date-expired campuses `Women Campus Swat` / `Kharan`).
3. **Private `53` vs. `54`/`55`:** Our structured parse counts `53` non-upgraded/non-closed/non-SSC campus rows in Table 2 (including `KIET` counted once as a `merged` notice referencing two campuses: `Shahrah-e-Faisal (PECHS)` and `North Nazimabad`, which if counted separately before/during merge or combined with historical edits yields `54` or `55`).

---

## 3. Parent Institution Mapping & Reconciliation

All **77 parent institution rows** (`49` Public + `28` Private) on `HEC-recognized-Campuses.aspx` were reconciled against `research/normalized/institutions.csv`:
- **Matched to `institutions.csv`:** **77 / 77 (100%)** (`all parent_institution_id non-empty = True`)
- **Exact name matches:** 9 campus rows
- **Alias / variant-matched:** 206 campus rows (e.g., `COMSATS Institute of Information Technology, Islamabad` -> `COMSATS University, Islamabad`; `SZABIST, Karachi` -> `Shaheed Zulfikar Ali Bhutto Institute of Science & Technology`; `Qurtaba` vs `Qurtuba`; `Karakurum` vs `Karakorum`; `Zia uddin` vs `Zia-ud-Din`; appended city names like `, Lahore` / `, Islamabad`). All alias pairs are preserved in `HEC_DUPLICATES_AND_CONFLICTS.csv`.

---

## 4. Critical Warnings, Expiries, Restrictions & Discrepancies

### 4.1 Recognition & Verification Status Distribution (N = 215)
- `hec_recognition_status`:
  - `recognized`: **159** (includes 125 active campuses + 15 VU Study Centers + 19 Sarhad SSCs, kept distinct via `campus_type` and `hec_entry_category`)
  - `restricted`: **25** (program-limited and/or date-bound campuses)
  - `not_applicable`: **17** (15 upgraded to full universities + 2 merged)
  - `suspended`: **14** (closed, permanently shut down, or admissions stopped/banned/discontinued)
- `verification_status`:
  - `official_listed`: **159**
  - `needs_review`: **48**
  - `expired`: **8** (HEC-published recognition/intake end-date is **prior to 27 November 2026**)

### 4.2 Date-Expired Campus Entries (End Date Before `2026-11-27`) — 8 Entries
1. **University of Swat** — `Women Campus Swat (w.e.f 15-01-2024 to 30-09-2025)`
2. **University of Balochistan** — `Kharan (w.e.f. 14-01-2024 to 31-01-2025)`
3. **Hamdard University** — `Islamabad` (`Admissions allowed ... up til 31-12-2024`; `Spring-2025` only for listed BS programs)
4. **Riphah International University** — `Malakand (up til Fall 2024)`
5. **Riphah International University** — `Islamabad (Gulberg Greens) up til December 31, 2024`
6. **Ibadat International University** — `Pakpattan` (`01-08-2023 to 31-12-2024` / `24-11-2023 to 31-12-2024`)
7. **DHA Suffa University** — `DHA City-Karachi` (`w.e.f. July 29, 2024 to December 31, 2025`)
8. **Indus University** — `North Campus-Karachi` (`w.e.f. 03-09-2024 to Fall 2025`)

### 4.3 Major Data Conflicts Identified
1. **Sector & Province Conflict (`Al-Kawthar University, Karachi`):** Listed as **Private / Sindh / Karachi** in `recognised.aspx`, but listed in the **Public Sector** table under **PUNJAB (S.No 14)** on `HEC-recognized-Campuses.aspx` with campus `Rashidabad, District Tando Allahyar` (which is in **Sindh**).
2. **Duplicate Serial Number:** Public Federal Territory table assigns `S. No 4` to both `National College of Arts (NCA), Lahore` and `Bahria University, Islamabad`.
3. **KIET Campus Merge vs. Detail Page:** `HEC-recognized-Campuses.aspx` states `City Campus (Shahrah-e-Faisal (PECHS) and North Nazimabad, Karachi)` merged into Main Campus (`Ahsanabad, Karachi`), while KIET's individual HEC detail page still lists departments at `Ahsanabad`, `North Nazimabad`, and `Shahrah-e-Faisal`.
4. **Main Campuses & Unlisted Campuses:** `HEC-recognized-Campuses.aspx` primarily catalogs **sub-campuses / additional campuses** (plus study centers/SSCs), not the main seat of every institution in the 285-entry directory. Additionally, `detail_campuses_raw` on individual HEC profile pages lists campuses for institutions not appearing in the 77-parent campus table — those require cross-verification rather than assuming recognition.

---

## 5. Breakdown by Province / Territory (N = 215 Entries)

| Province / Territory | Total Entries | Notes |
|---|---:|---|
| `Punjab` | 90 | Includes campuses, VU study centers, upgraded, and closed entries |
| `Sindh` | 42 | |
| `Khyber_Pakhtunkhwa` | 38 | Includes 15 Sarhad Distance Education SSCs in KP |
| `ICT` | 19 | Includes 4 Sarhad Distance Education SSCs in Islamabad |
| `Balochistan` | 15 | |
| `AJK` | 4 | |
| `Gilgit_Baltistan` | 3 | KIU sub-campuses (Hunza, Diamer/Chilas, Ghizer) |
| `other` (international) | 4 | SZABIST Dubai, Sarhad Ras-Al-Khaimah (discontinued), Greenwich Mauritius, AKU London |
| **Total** | **215** | |

---

## 6. Output Files

- Raw extract: [`research/raw/hec_campuses_raw.csv`](../raw/hec_campuses_raw.csv) (215 rows)
- Normalized dataset: [`research/normalized/campuses.csv`](../normalized/campuses.csv) (215 rows)
- Conflicts & aliases: [`research/conflicts/HEC_DUPLICATES_AND_CONFLICTS.csv`](../conflicts/HEC_DUPLICATES_AND_CONFLICTS.csv) (120 rows total across institutions + campuses)
- Saved evidence: `research/evidence/hec/campuses.html`, `research/evidence/hec/campuses_browser_final.png`, `research/evidence/hec/recognized_campuses_api.json`
