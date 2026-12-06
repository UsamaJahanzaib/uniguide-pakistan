# Stage 17.4.4 — Geographic Validation Report

**Date:** 2026-12-05

---

## 1. Campus vs. Headquarters Verification
- **Islamabad / ICT (`SE_ICT_ISB_STRICT`):** Returned only Islamabad campuses (`Air University`, `COMSATS Islamabad — Main Campus`, `NUML Islamabad`). `COMSATS Abbottabad` (`Khyber_Pakhtunkhwa`) was excluded.
- **Abbottabad / KP (`SE_ABBOTTABAD_KPK`):** Returned `2` Abbottabad campuses (`COMSATS Abbottabad`, `UET Abbottabad`), confirmed in both live API probe and Browser MCP QA.
- **Lahore / Punjab (`CS_LAHORE_PUNJAB`, `BBA_PUBLIC_LAHORE`):** Returned only Lahore campuses (`COMSATS Lahore`, `PU`, `UET Lahore`).
- **Missing/Unresolved Campus (`Unresolved Univ`):** Excluded from all location-filtered queries; never treated as a match.
- **Relocation Enabled (`P-11`):** Included out-of-province campuses with explicit `preference_mismatches` (`"Campus in 'ICT' (relocation enabled)."`).
