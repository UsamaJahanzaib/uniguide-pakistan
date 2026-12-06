# Stage 19 — Campus & Institution Identity Reconciliation Report

**Date:** 2026-12-06  
**Scope:** Read-only reconciliation of `285` institutions and `500` campuses + Stage 19 findings.

---

## 1. Institution Identity Conflicts & Flags
- **Rename / Upgrade Claim (`CONFLICTING_OFFICIAL_EVIDENCE`):** `Al-Karam International Institute, Bhera` (`akii.edu.pk`) brands itself *"Al-Karam International University"* (Federal Chartered University, HEC & PBC) and lists `Bhera, Islamabad`. DB `canonical_name` preserved pending human charter verification.
- **Unresolved DB Classifications:** `59` `classification_pending`, `18` `needs_review`, `5` `suspended`.
- **Malformed DB Website URL:** `Benazir Bhutto Shaheed University of Technology & Skill Development, Khairpur Mirs` stores `https://www.under%20process.pk/`.
- **Apex vs `www.` Domain Splits:** `GCU Lahore`, `GCUF`, `Indus Valley`, `Al-Hamd`, and `Al-Kawthar` failed on `www.` (DNS/QUIC/timeout) while resolving on apex domains (`gcu.edu.pk`, `gcuf.edu.pk`, `indusvalley.edu.pk`, `aiu.edu.pk`, `alkawthar.edu.pk`).

## 2. Campus Reconciliation Status
- **DB Main Campuses:** `280 / 285` remain `hec_recognition_status = 'unverified'` (`260` `operational_status = 'unknown'`).
- **DB Unresolved Offerings:** `20` `unresolved_campus` offerings (`UET Lahore: 9`, `Riphah: 5`, `University of the Punjab: 4`, `UAF: 2`) preserved for human review.
- **Stage 19 Multi-Campus Evidence:** Verified campus splits at `Al-Hamd` (`Quetta Main`, `Islamabad HEC NOC`, `NISA Girls`), `Al-Kawthar` (`Main Karachi`, `Rashidabad HEC NOC`), `GCUF` (`Main`, `Hafizabad`, `Chiniot`, `Samundri`), `Ghazi` (`City`, `New`), and `ILMA` (`Main Korangi Creek`, `Gulshan`).
- **Affiliated Colleges vs Campuses:** Kept strictly separate (`1,229` `recognized_college` accreditation rows never merged into `campuses`).
