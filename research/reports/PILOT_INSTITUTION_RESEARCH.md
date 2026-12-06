# Stage 3 — Pilot Institution Research Report

**Date:** 2026-12-01  
**Scope:** 20 representative Pakistani Higher Education Institutions (`P01`–`P20`) across all provinces/territories, public & private sectors, and general/engineering/medical/agriculture/computing/languages specializations.  
**Dependency Note:** Stage 2 integrity audit approval remains a separate prerequisite for full research foundation sign-off (`RESEARCH_CHECKLIST.csv` preserves `NEEDS_REVIEW` on Stage 1, Stage 2, and Stage 3).

---

## 1. Executive Summary & Compiled Totals

All 20 pilot institutions (`P01`–`P15` via browser subagents + PDF extraction; `P16`–`P19` via direct HTTP/AJAX/PDF retrieval; `P20` MUET via Stage 2 verified regulator records due to Cloudflare 403) have been compiled into the Stage 3 normalized datasets:

| Normalized File | Row Count | Unique PKs | Bad FKs | Missing `source_url` |
|---|---:|---:|---:|---:|
| [programs.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/normalized/programs.csv) | 3,152 | 3,152 | 0 | 0 |
| [program_offerings.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/normalized/program_offerings.csv) | 3,152 | 3,152 | 0 | 0 |
| [eligibility_rules.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/normalized/eligibility_rules.csv) | 182 | 182 | 0 | 0 |
| [admission_cycles.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/normalized/admission_cycles.csv) | 61 | 61 | 0 | 0 |
| [fee_schedules.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/normalized/fee_schedules.csv) | 793 | 793 | 0 | 0 |
| [scholarships.csv](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/normalized/scholarships.csv) | 226 | 226 | 0 | 0 |

---

## 2. Pilot Coverage Matrix (P01–P20)

| ID | Institution | Province | Sector | Type | Programs / Offerings | Elig. Rules | Adm. Cycles | Fee Rows | Scholarships | Method & Status |
|---|---|---|---|---|---:|---:|---:|---:|---:|---|
| P01 | University of the Punjab | Punjab | public | General | 685 | 3 | 5 | 5 | 6 | Browser + 7 PDFs (Spring 2027 PG/PGD Law open) |
| P02 | COMSATS University Islamabad | ICT | public | Engg/CS | 268 | 87 | 6 | 28 | 10 | Browser + 2 Guides (Spring 2027 open, 7 campuses) |
| P03 | NUST | ICT | public | Engg/Sci | 151 | 2 | 6 | 4 | 5 | Browser + 2 PDFs (NET-2027 & PhD Spring 2027) |
| P04 | Quaid-i-Azam University | ICT | public | General | 107 | 4 | 2 | 8 | 56 | Browser + 3 PDFs (Fall 2026 closed; Spring 2027 ad Dec 6) |
| P05 | University of Karachi | Sindh | public | General | 178 | 1 | 3 | 166 | 12 | Browser + 5 PDFs (Morning closed; Evening open) |
| P06 | University of Balochistan | Balochistan | public | General | 82 | 3 | 3 | 0 | 1 | Browser (mid-session DNS outage blocked fee PDFs) |
| P07 | UET Peshawar | KPK | public | Engineering | 71 | 4 | 3 | 6 | 7 | Browser + 2 Prospectuses (Fall 2026 closed) |
| P08 | University of Central Punjab | Punjab | private | General | 115 | 3 | 2 | 80 | 8 | Browser + Calendar PDF (Fall 2026 closed) |
| P09 | Aga Khan University | Sindh | private | Medical | 21 | 3 | 4 | 20 | 2 | Browser + 23 PDFs (Cycle 2027 open) |
| P10 | King Edward Medical University | Punjab | public | Medical | 129 | 3 | 5 | 5 | 5 | Browser + 17 PDFs (AVS 2027-30 open; MBBS closed) |
| P11 | University of Agriculture Faisalabad | Punjab | public | Agriculture | 212 | 2 | 2 | 57 | 62 | Browser + 10 PDFs (2026-27 closed) |
| P12 | UET Lahore | Punjab | public | Engineering | 247 | 3 | 4 | 6 | 4 | Browser + 8 PDFs (Spring 2027 UG/PG & ADP open) |
| P13 | SBBWU Peshawar | KPK | public | Women's | 77 | 2 | 2 | 3 | 17 | Browser + 9 PDFs (Fall 2026 closed) |
| P14 | AJK University of Bhimber | AJK | public | General | 21 | 3 | 2 | 30 | 3 | Browser + Fee PDF (Fall 2026 open till Nov 30) |
| P15 | Karakoram International University | GB | public | General | 101 | 49 | 4 | 8 | 5 | Browser + 4 PDFs (Main closed; Hunza open) |
| P16 | NUML | ICT | public | Languages/CS | 127 | 2 | 2 | 11 | 5 | Direct HTTP + 3 PDFs (Fall 2026 closed) |
| P17 | Riphah International University | ICT | private | General/Med | 275 | 1 | 3 | 253 | 7 | Direct HTTP/AJAX (Spring & Medical campaigns open) |
| P18 | FAST-NUCES | ICT | private | CS/Engg | 105 | 4 | 2 | 3 | 6 | Direct HTTP (Annual Fall-only; 6 campuses) |
| P19 | Air University | ICT | public | Engg/CS/Mgmt | 100 | 3 | 1 | 100 | 5 | Direct HTTP (Spring 2027 open till Dec 15, 2026) |
| P20 | MUET Jamshoro | Sindh | public | Engineering | 80 | 0 | 0 | 0 | 0 | Stage 2 PEC/NCEAC/PCATP/HEC fallback (Cloudflare 403 block) |
| **TOTAL** | **20 Institutions** | **All 6 Regions** | **15 Pub / 5 Priv** | **All Types** | **3,152** | **182** | **61** | **793** | **226** | **20/20 compiled** |

---

## 3. Evidence & Raw Artifacts Created
- Raw JSON datasets (`20` files): `research/raw/stage3/*_research.json`
- Official PDF & HTML evidence archives: `research/evidence/stage3/p01_pu/` through `research/evidence/stage3/p20_muet/`
- Compiler & validator scripts: `stage3_compile_results.py`, `validate_stage3.py`
