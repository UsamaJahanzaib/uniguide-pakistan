# Stage 9C.1 — AKU Fee PDF Content Audit (`STAGE_9C_1_AKU_FEE_PDF_CONTENT_AUDIT.md`)

**Verification Baseline:** `2026-12-03` (`2026-12-03T23:02:58+05:00` – `23:03:40+05:00`)  
**Parser:** `pypdf 7.2.0` against all `12` official `HTTP 200` PDFs on `https://www.aku.edu/admissions/Documents/`

---

## 1. Extracted Content Across All 12 Official AKU Fee PDFs (Page 1 of 1 Each)

Every PDF below is `1` page (`num_pages = 1`), lists **both** `2026-2027` and `2027-2028** (provisional `**`), and provides **both** `Fees for Residential Student (PKR)` and `Fees for Non-Residential Student (US$)`:

| PDF (`source_url` suffix) | Document Title & Degree | Sessions | Residential PKR (`2026-2027` / `2027-2028**`) Tuition (Annual) | Residential PKR Admission / Security Deposit (Refundable) | Non-Residential USD (`2026-2027`) Tuition (Annual) | Other Mandatory & Hostel Charges | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `fee-structure-ASDH.pdf` | `Associate of Science in Dental Hygiene (ASDH)` | `2026-2027 & 2027-2028` | `468,000` / `516,000` | Adm `97,000` / `107,000`; Sec `4,000` / `4,500` | (Extracted; USD table present) | Health `32,000/yr`, Grad `34,000` once, Activity `4,500/yr`, Phys Exam `23,000` once, Hostel `48,000/mo`, AC `19,000/mo` | **VERIFIED_CURRENT** |
| `fee-structure-MBBS.pdf` | `MBBS` (5-year multi-column PKR & USD) | 5-yr schedule (`2026-27` Yr1..Yr5) | Yr1 `1,704,000` (Yr2 `1,875,000`, Yr3 `2,064,000`, Yr4 `2,270,000`, Yr5 `2,499,000`) | Yr1 Adm `255,000`; Sec `19,000` | Yr1 `38,120` (Yr2 `39,000`..Yr5 `42,000`) | Health `32,000/yr`, Grad `34,000` once, Activity `5,000/yr`, Phys Exam `23,000` once | **VERIFIED_CURRENT** |
| `fee-structure-MECD.pdf` | `Master of Early Child Development (MECD)` | `2026-2027 & 2027-2028` | `744,000` / `816,000` | Adm `91,000` / `100,000`; Sec `3,000` / `3,000` | USD table present (`Adm 1,620`) | Health `32,000/yr`, Grad `34,000`, Activity `4,500/yr`, Phys Exam `23,000`, Hostel `48,000/mo` | **VERIFIED_CURRENT** |
| `fee-structure-MHPE.pdf` | `Master of Health Professions Education (MHPE)` | `2026-2027 & 2027-2028` | `960,000` / `1,056,000` | Adm `91,000` / `100,000`; Sec `15,000` / `17,000` | USD table present (`Adm 1,620`) | Health `32,000/yr`, Grad `34,000`, Activity `4,500/yr`, Phys Exam `23,000`, Hostel `48,000/mo` | **VERIFIED_CURRENT** |
| `fee-structure-MHPM.pdf` | `Master of Health Policy and Management (MHPM)` | `2026-2027 & 2027-2028` | `960,000` / `1,056,000` | Adm `91,000` / `100,000`; Sec `15,000` / `17,000` | USD table present (`Adm 1,620`) | Health `32,000/yr`, Grad `34,000`, Activity `4,500/yr`, Phys Exam `23,000`, Hostel `48,000/mo` | **VERIFIED_CURRENT** |
| `fee-structure-MPhil-BBS.pdf` | `MPhil in Biological and Biomedical Sciences` | `2026-2027 & 2027-2028` | (Annual tuition in PDF) | Adm `86,000` / `95,000`; Sec `15,000` / `17,000` | USD table present | Health `32,000/yr`, Grad `34,000`, Activity `4,500/yr`, Phys Exam `23,000`, Hostel `48,000/mo` | **VERIFIED_CURRENT** |
| `fee-structure-MSHDS.pdf` | `MSc in Health Data Science (MSHDS)` | `2026-2027 & 2027-2028` | `1,068,000` / `1,176,000` | Adm `91,000` / `100,000`; Sec `15,000` / `17,000` | `14,640` (`2027-28`: `15,120`) | Health `32,000/yr`, Grad `34,000`, Immunization `16,000` (`2027` PKR only), Hostel `48,000/mo` | **VERIFIED_CURRENT** |
| `fee-structure-MSHM.pdf` | `MSc in Healthcare Management (MSHM)` | `2026-2027 & 2027-2028` | `1,584,000` / `1,740,000` | Adm `91,000` / `100,000`; Sec `15,000` / `17,000` | `20,520` (`2027-28`: `21,120`) | Health `32,000/yr`, Grad `34,000`, Immunization `16,000` (`2027` PKR only), Hostel `48,000/mo` | **VERIFIED_CURRENT** |
| `fee-structure-MSPH.pdf` | `MSc in Public Health (MSPH)` | `2026-2027 & 2027-2028` | `960,000` / `1,056,000` | Adm `91,000` / `100,000`; Sec `15,000` / `17,000` | `15,360` (`2027-28`: `15,840`) | Health `32,000/yr`, Grad `34,000`, Immunization `16,000` (`2027` PKR only), Hostel `48,000/mo` | **VERIFIED_CURRENT** |
| `fee-structure-MSc-EB.pdf` | `MSc in Epidemiology and Biostatistics` | `2026-2027 & 2027-2028` | `960,000` / `1,056,000` | Adm `91,000` / `100,000`; Sec `15,000` / `17,000` | USD table present | Health `32,000/yr`, Grad `34,000`, Activity `4,500/yr`, Phys Exam `23,000`, Hostel `48,000/mo` | **VERIFIED_CURRENT** |
| `fee-structure-PhD-HS.pdf` | `PhD in Health Sciences` | `2026-2027 & 2027-2028` | `1,632,000` / **`To be updated`** | Adm `146,000` / `161,000`; Sec `15,000` / `17,000` | USD table present (`Adm 793`) | Health `32,000/yr`, Grad `34,000`, Activity `4,500/yr`, Phys Exam `23,000`, Hostel `48,000/mo` | **VERIFIED_CURRENT** (`2027-28` tuition TBD) |
| `fee-structure-mbioethics.pdf` | `Master of Bioethics (MBE)` | `2026-2027 & 2027-2028` | `960,000` / `1,056,000` | Adm `91,000` / `100,000`; Sec `15,000` / `17,000` | USD table present (`Adm 1,617`) | Health `32,000/yr`, Grad `34,000`, Activity `4,500/yr`, Phys Exam `23,000`, Hostel `48,000/mo` | **VERIFIED_CURRENT** |

---

## 2. Reconciliation Against Existing DB (`20` AKU `fee_schedules`)

1. **Component Completeness Gap:** In `uniguide_test_6b`, `ASDH`, `MECD`, and `MPhil-BBS` have **`0` `fee_components`**, and the remaining `9` matching schedules have only **`1`** `fee_component` (`tuition`), omitting `Admission Fee`, `Security Deposit (Refundable)`, `Student Health Fees`, `Graduation Fee`, `Student Activity Fee`, `Physical Examination`, and `Hostel` charges.
2. **Missing Non-Residential (`USD`) Schedules:** Every PDF contains a full `Non-Residential Student (US$)` schedule that is absent from the `20` DB records (all `20` DB records are `National / Residential Pakistani`, `PKR`).
3. **Additional `8` DB Schedules Not in Stage 9C 12-PDF Set:** `BEd`, `BS`, `BScN`, `MEd (2023-24 Stale)`, `MPhil-E`, `MScN`, `PhD-E`, `PhD-HS-nursing` — `MEd` remains `VERIFIED_HISTORICAL` (`2023-24 (Stale)`).
