# Stage 19 — 6,982-Program Deduplication & Quality Audit Report

**Date:** 2026-12-06  
**Source Artifact:** [program_quality_audit.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/proposals/stage19/program_quality_audit.json)

---

## 1. Quantitative Deduplication & Noise Breakdown

| Category | DB Baseline (`N=20`) | Stage 19 Batches 1–27 (`N=179`) | Combined (`6,982` Raw) |
|---|---:|---:|---:|
| **Raw Extracted Program Records** | **2,621** | **4,361** | **6,982** |
| **Invalid / Noise / Non-Program Lines** | 0 | **131** | **131** |
| **Exact Case-Insensitive Duplicates (within same institution)** | **115** | 0 | **115** |
| **Valid Distinct Program Entries (after noise & exact-dup filter)** | **2,506** | **4,230** | **6,736** |
| **Potential Duplicate Groups Requiring Human Review** | **139** | **240** | **379** |
| **Campus-Specific Offerings with Explicit Official Evidence** | **3,132** (`3,152` - `20` `unresolved_campus`) | Batch 1 + Recovery multi-campus (`Al-Hamd`, `Al-Kawthar`, `GCUF`, `Ghazi`, `ILMA`) | `3,132` DB + pending proposals |

*(Note: Targeted `86`-institution recovery added `280` HTTP programs + `362` browser-verified listings across `21` newly recovered institutions as separate recovery artifacts pending merge/dedup.)*

---

## 2. Noise & Quality Defects Identified
1. **Regex False Positives (`131` Stage 19 rows):** Fee/merit-list/prospectus headings and slogans matching degree prefixes (`"MBBS & BDS Fee Structures"`, `"BS-Nursing Merit List 2026"`, `"MBBS / BDS Prospectus"`, `"Be a Part of the GAUS Family"`, `"MS Office"`). Excluded from valid counts.
2. **DB Exact Duplicates (`115` rows):** Same `(institution_id, LOWER(official_title))` appearing multiple times in `programs` (e.g., morning/evening or duplicate entries that belong at `program_offerings` level).
3. **Normalized Potential Duplicates (`379` groups):** Parenthetical suffixes or punctuation variations (`BS (Computer Science)` vs `BS Computer Science`) preserved for human review rather than auto-deleted.
