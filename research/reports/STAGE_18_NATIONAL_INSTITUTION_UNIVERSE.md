# Stage 18 — National Institution Universe

**Date:** 2026-12-06  
**Scope:** Authoritative definition and reconciliation of the Pakistani Higher Education Institution (HEI) universe for a **Full National Launch**.

---

## 1. Authoritative Inclusion Criteria
UniGuide Pakistan's national directory tracks **HEC-recognized degree-awarding institutions** listed on the Higher Education Commission (HEC) official directory (`recognised.html`, `285` entries) and their authorized campuses, while maintaining strict type separation:

| Category | In-Scope for Primary Directory? | Current DB Count | Governance Rule |
|---|---|---:|---|
| **Public Universities** | Yes (Primary) | `165` total public (`146` `university`, `19` `classification_pending`) | Chartered by Federal/Provincial assemblies; `public` sector |
| **Private Universities** | Yes (Primary) | `120` total private (`80` `university`, `40` `classification_pending`) | Chartered private HEIs; `private` sector |
| **Degree-Awarding Institutions (DAIs)** | Yes (Primary — requires explicit classification) | Included within `59` `classification_pending` / `226` `university` | Must be distinguished from full universities once `classification_pending` is resolved |
| **Recognized Constituent / Sub-Campuses** | Yes (Child of Parent University) | `215` sub-campuses (`500` total campuses incl. `285` main) | Stored in `campuses` table linked via `parent_institution_id` |
| **Recognized Affiliated Colleges** | Out-of-scope as top-level universities | Tracked separately via `institution_affiliations` & `accreditations` (`1,229` `recognized_college` rows) | Never conflated with chartered universities/DAIs |
| **Suspended / Closed Institutions** | Retained with explicit warning status | `5` `operational_status = 'suspended'` | Preserved for historical transparency; never silently deleted |
| **Illegal / Unrecognized DAIs & Foreign Collaborations** | Excluded from recognized directory (advisory reference only) | Evidence archived in `illegal_dais.html` & `foreign_collab.html` | Never listed as recognized institutions |

---

## 2. National Distribution in Database (`N = 285`)

| Province / Territory | Public University | Public Pending | Private University | Private Pending | Total |
|---|---:|---:|---:|---:|---:|
| **Punjab** | 53 | 4 | 30 | 18 | **105** |
| **Sindh** | 29 | 6 | 29 | 19 | **83** |
| **Khyber Pakhtunkhwa** | 31 | 5 | 9 | 2 | **47** |
| **ICT (Islamabad)** | 13 | 4 | 9 | 1 | **27** |
| **Balochistan** | 11 | 0 | 1 | 0 | **12** |
| **AJK** | 7 | 0 | 2 | 0 | **9** |
| **Gilgit-Baltistan** | 2 | 0 | 0 | 0 | **2** |
| **National Total** | **146** | **19** | **80** | **40** | **285** |

---

## 3. Reconciliation Against Official HEC Registry
- Local archived HEC directory (`research/evidence/hec/recognised.html` + `285` `detail_pages/`) matches the database **1-for-1** (`directory_index` `1` through `285`, `0` missing indices, `0` duplicate normalized `canonical_name` entries).
- Live web reference (`hec.gov.pk`) reports **~262+ active recognized universities/DAIs** (`~148` public, `~114` private). The `285` DB rows encompass those active institutions plus `5` `suspended` institutions and `59` `classification_pending` / DAI / recently chartered entries, requiring a final live delta check against `hec.gov.pk` before launch to confirm whether any newly chartered 2025–2026 universities need addition.
