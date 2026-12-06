# Production Readiness Audit — University & Program Coverage

**Audit Date:** 2026-12-06  
**Source:** Live read-only SQL inspection of `uniguide_test_6b` / `uniguide_preview_dev`.

---

## 1. Institution Coverage Overview
- **Total Institutions in Database:** `285`
  - **Published for Public Launch:** **`0` (`0.0%`)**
  - **Draft (Unpublished):** `285` (`100.0%`)
- **Chartered / Classified Universities:** `226` (`79.3%`)
- **Classification Pending:** `59` (`20.7%`)
- **Sector Split:** `165` Public (`57.9%`), `120` Private (`42.1%`)
- **Operational Status:** `280` Active, `5` Suspended

---

## 2. Campus & Geographic Coverage
- **Total Campuses:** `500` (`0` published)
- **HEC Recognition Breakdown:**
  - `recognized`: `125` (`25.0%`)
  - `unverified`: `280` (`56.0%`)
  - `not_applicable`: `51` (`10.2%`)
  - `restricted`: `25` (`5.0%`)
  - `suspended`: `19` (`3.8%`)

---

## 3. Academic Program & Offering Coverage
- **Total Programs:** `2,621` (`0` published)
  - Undergraduate: `1,164` (`44.4%`)
  - Postgraduate: `913` (`34.8%`)
  - Doctoral: `360` (`13.7%`)
  - Diploma: `82` (`3.1%`)
  - Certificate: `60` (`2.3%`)
  - Professional: `42` (`1.6%`)
- **Total Campus-Program Offerings:** `3,152` (`0` published)
  - `verified_main_campus`: `2,386` (`75.7%`)
  - `verified_stage1_sub_campus`: `575` (`18.2%`)
  - `verified_city_site_of_main`: `157` (`5.0%`)
  - `unresolved_campus`: `20` (`0.6%`)
  - `virtual_online`: `14` (`0.4%`)

---

## 4. Supporting Decision-Data Coverage (Draft Only)
- **Eligibility Rules:** `182` rules across a small subset of institutions (`0` with populated `structured_criteria`).
- **Admission Cycles:** `61` records (`24` open, `24` closed, `7` not_announced, `6` announced).
- **Fee Schedules:** `793` schedules (`2,562` fee components).
- **Scholarships:** `226` records.
- **Accreditations:** `10,788` records (spanning PEC, NCEAC, PMDC, HEC, etc.).

## 5. Coverage Conclusion
While the **research database** holds substantial national breadth (`285` institutions, `500` campuses, `2,621` programs, `3,152` offerings), **public student-facing coverage is currently `0%`** because zero records have passed the publication workflow (`published_institutions = 0`). Furthermore, eligibility rule coverage (`182` unstructured rules) and campus verification (`280` unverified campuses) are concentrated unevenly across institutions.
