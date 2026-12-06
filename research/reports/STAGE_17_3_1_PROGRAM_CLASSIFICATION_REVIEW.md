# Stage 17.3.1 — Program Classification & Scope Review

**Date:** 2026-12-05

---

## 1. Academic Level Misclassifications
| Institution | Program ID | Official Title | Current DB `level` | Official Evidence Level | Action Proposed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **UCP** | `9974a3ff-5767-48fc-9368-5670a6f089ca` | `M. Sc. Electrical Engineering` | `undergraduate` (duration `2.0`) | **Postgraduate** (`/postgraduate/`, `>= 2.00 CGPA`, `Graduate Admission Committee`) | `READY_FOR_HUMAN_REVIEW` (`CORR-UCP-LVL-01`) — Reclassify to `postgraduate`. |
| **UCP** | `c52e7afa-fb89-49f7-8a05-6eb867fe8440` | `M. Sc. Mechanical Engineering` | `undergraduate` (duration `2.0`) | **Postgraduate** (`/postgraduate/`, `>= 2.00 CGPA`, `Graduate Admission Committee`) | `READY_FOR_HUMAN_REVIEW` (`CORR-UCP-LVL-02`) — Reclassify to `postgraduate`. |

*(UCP `BBA – Post ADP` and `BS Computer Science - Post ADP` remain `undergraduate` but are lateral 14-year ADP pathways and must be excluded from HSSC-based recommendations.)*

---

## 2. Scope & Granularity Controls
1. **Institution-Wide vs Program-Specific:**
   - **FAST-NUCES `ce2ee93c`:** Currently `institution_or_level_wide`; must be split into program-group rules (Engineering `60%` vs Computing `50%`).
   - **COMSATS:** `22` BS rules are stored as `institution_or_level_wide` even though `admissions.comsats.edu.pk/eligibility?pt=BS` publishes per-program rules. Do **not** attach them to individual campus `offering_id`s without campus-specific verification (only `40474ea8` is offering-specific for `BS Statistics` Lahore).
   - **UCP `bef91fef` & UAF `524f3a8a`:** Both are `institution_or_level_wide` (`45.0%`) placeholders that understate Computing (`50%`) and Engineering (`60%`) thresholds.
2. **Session-Specific Rules:**
   - **QAU `9afb8dd8`:** `USAT waived for Fall 2026` is explicitly **admission-session-specific** (`Fall 2026` / `2026-27`) and must not be treated as a permanent waiver across future cycles.
3. **Equivalence & Subject Compatibility:**
   - IBCC equivalence is required for A-Level / foreign qualifications across all 5 institutions.
   - Pre-Medical compatibility is **not** assumed: explicitly verified as **allowed with Math deficiency** for Computing at FAST-NUCES, COMSATS, UCP (`BS CS`), and **allowed with 40% quota + Math course** at UCP (`B.Sc. EE`), **disallowed** for FAST-NUCES Engineering, and **unverified** for QAU Computing.
