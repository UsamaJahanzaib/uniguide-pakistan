# National Data Reconciliation Manifest (Stage 22)

**Date:** 2026-12-06  
**Reproducible Artifact:** [reproducible_manifest.json](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/proposals/stage22/reproducible_manifest.json)

---

## 1. Source-by-Source Program Reconciliation

| Source | Raw Records | Noise / Invalid | Exact Duplicates | Valid Distinct Records | Potential Dup Groups |
|---|---:|---:|---:|---:|---:|
| **Original DB (`uniguide_test_6b`, 20 insts)** | 2,621 | 0 | 115 | **2,506** | 139 |
| **Stage 19 Batches 1–27 (`batch_01..27`)** | 4,361 | 131 | 0 | **4,230** | 240 |
| **Pre-Recovery Valid Subtotal** | **6,982** | **131** | **115** | **6,736** | **379** |
| **`recovery_86_proposals.json` (16 insts)** | +280 | 0 | 0 | **+280** | — |
| **`recovery_browser_10.json` (non-overlapping)** | +192 | 0 | 0 | **+192** | — |
| **Combined Post-Recovery Total** | **7,454** | **131** | **115** | **7,208** | **397** |

---

## 2. Exact Explanation of `6,736` vs. `7,208`
- **`6,736`** = `2,506` (DB distinct) + `4,230` (Stage 19 Batches 1–27 valid after removing `131` noise rows) — **before** incorporating targeted recovery.
- **`+472`** valid recovered programs were added from `recovery_86_proposals.json` (`+280`) and the non-overlapping institutions in `recovery_browser_10.json` (`+192` out of `362`, excluding `170` overlapping listings already captured in `recovery_86`).
- **`6,736 + 472 = 7,208`** (`2,506 + 4,702`).

## 3. Offerings & Eligibility Baseline
- **Campus-Specific Offerings (DB):** `3,152` total (`3,132` mapped to verified/virtual campuses + `20` `unresolved_campus`).
- **Eligibility Rules (DB):** `182` total (`134` `institution_or_level_wide`, `48` `offering_specific`, all `182` storing `'null'::jsonb`).
