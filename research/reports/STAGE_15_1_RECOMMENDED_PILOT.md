# Stage 15.1 — Recommended Pilot for Formal Review (`STAGE_15_1_RECOMMENDED_PILOT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.1 — Safe Pilot Identification (Read-Only Recommendation)  
**Date:** 2026-12-05  

> **Governance Notice:** Recommending an institution to enter the formal two-person review workflow (`draft` -> `submitted` -> `approved` -> `published`) is **not** an approval or publication action. All records remain `draft` until reviewed and approved by two distinct authorized users.

---

## 1. Selection Criteria

Out of `285` draft institutions, **14 institutions** pass all `published_institutions` base gates, have deep Stage 3 coverage (`documented_stage3_main_campus`, `programs > 0`, `program_accreditations > 0`, `admission_cycles > 0`, `fee_schedules > 0`, `scholarships > 0`), and have **0** pending or blocked entries in the 365-entry Stage 9D.1 correction manifest.

From those 14 clean candidates, the following **5-institution pilot** is recommended for the first formal review batch, providing coverage across **Public & Private sectors**, **Federal (ICT) & Provincial (Punjab)** jurisdictions, and **single-campus & multi-campus** institutions:

---

## 2. Recommended Pilot Institutions

### 1. Quaid-i-Azam University (QAU)
- **Institution ID:** `6fcfc0cd-464a-5637-a069-263da43397ce` (`slug`: `quaid-i-azam-university`, Public, `Islamabad`, `ICT`)
- **Official Source Records:**
  - Website: `https://www.qau.edu.pk/`
  - HEC Directory Source: `https://www.hec.gov.pk/english/universities/Pages/Islamabad/Quaid-i-Azam-University.aspx`
- **Evidence Verification Status:** `institutions.verification_status = 'official_listed'`; `fact_verifications` = `official_listed` (`source_id`: `e1e5f3c8-d112-58cb-a5c8-36aae6aa2e01`, verified `2026-11-27`)
- **Recognition Status:** `HEC` `recognized` (`official_listed`)
- **Outstanding Corrections:** `0` (`PENDING: 0`, `NEEDS_MORE_EVIDENCE: 0`, `DEFERRED: 0`)
- **Publication Gate Results:** Passes `published_institutions` base gates (`active`, `official_listed`). Main campus is `documented_stage3_main_campus` (`active`). `107` programs, `56` accreditations (`56` `official_listed`), `2` admission cycles (`1` `announced`, `1` `closed`), `8` fee schedules, `56` scholarships.
- **Missing Evidence / Notes:** None blocking review; `0` sub-campuses (single-campus federal university).
- **Eligible to Enter Formal Review?** **Yes**

### 2. National University of Computer & Emerging Sciences (FAST-NUCES)
- **Institution ID:** `76bece51-c043-553e-b3ee-8f94108c82fe` (`slug`: `national-university-of-computer-and-emerging-sciences`, Private, `Islamabad`, `ICT`)
- **Official Source Records:**
  - Website: `http://www.nu.edu.pk/`
  - HEC Directory Source: `https://www.hec.gov.pk/english/universities/Pages/Islamabad/National-University-of-Computer-and-Emerging-Sciences.aspx`
- **Evidence Verification Status:** `official_listed`; `fact_verifications` = `official_listed` (`source_id`: `2f380a4a-7124-54e2-884e-c060a98d2044`, verified `2026-11-27`)
- **Recognition Status:** `HEC` `recognized` (`official_listed`)
- **Outstanding Corrections:** `0` (`PENDING: 0`, `NEEDS_MORE_EVIDENCE: 0`, `DEFERRED: 0`)
- **Publication Gate Results:** Passes base gates (`active`, `official_listed`). Main campus is `documented_stage3_main_campus` (`active`); `4` sub-campuses `recognized` (`active`), `1` sub-campus `restricted` (`active`, automatically excluded by `published_campuses` view gate). `37` programs, `110` accreditations (`110` `official_listed`), `2` admission cycles (`closed`), `3` fee schedules, `6` scholarships.
- **Missing Evidence / Notes:** `1` restricted sub-campus is intentionally filtered out by `published_campuses`.
- **Eligible to Enter Formal Review?** **Yes**

### 3. COMSATS University, Islamabad
- **Institution ID:** `113b2d5c-090e-55be-a086-86c09abe309a` (`slug`: `comsats-university-islamabad`, Public, `Islamabad`, `ICT`)
- **Official Source Records:**
  - Website: `https://www.comsats.edu.pk/`
  - HEC Directory Source: `https://www.hec.gov.pk/english/universities/Pages/Islamabad/COMSATS.aspx`
- **Evidence Verification Status:** `official_listed`; `fact_verifications` = `official_listed` (`source_id`: `ae116971-19df-5b95-9851-97c503f93d6c`, verified `2026-11-27`)
- **Recognition Status:** `HEC` `recognized` (`official_listed`)
- **Outstanding Corrections:** `0` (`PENDING: 0`, `NEEDS_MORE_EVIDENCE: 0`, `DEFERRED: 0`)
- **Publication Gate Results:** Passes base gates (`active`, `official_listed`). Main campus `documented_stage3_main_campus` (`active`) + `6` `recognized` sub-campuses. `111` programs, `190` accreditations (`187` `official_listed`, `2` `needs_review`, `1` `expired` — expired record automatically excluded by `published_accreditations`), `6` admission cycles (`open`), `28` fee schedules, `10` scholarships.
- **Missing Evidence / Notes:** Reviewer should confirm the `2` `needs_review` accreditations remain excluded or unsubmitted if unresolved.
- **Eligible to Enter Formal Review?** **Yes**

### 4. University of Agriculture, Faisalabad (UAF)
- **Institution ID:** `498df844-afa7-53a3-88f7-97c7976e9822` (`slug`: `university-of-agriculture`, Public, `Faisalabad`, `Punjab`)
- **Official Source Records:**
  - Website: `http://www.uaf.edu.pk/`
  - HEC Directory Source: `https://www.hec.gov.pk/english/universities/Pages/Punjab/University-of-Agriculture.aspx`
- **Evidence Verification Status:** `official_listed`; `fact_verifications` = `official_listed` (`source_id`: `1bfa32ea-c3be-54a8-9680-ab53cfb4978d`, verified `2026-11-27`)
- **Recognition Status:** `HEC` `recognized` (`official_listed`)
- **Outstanding Corrections:** `0` (`PENDING: 0`, `NEEDS_MORE_EVIDENCE: 0`, `DEFERRED: 0`)
- **Publication Gate Results:** Passes base gates (`active`, `official_listed`). Main campus `documented_stage3_main_campus` (`active`) + `3` `recognized` sub-campuses. `124` programs, `46` accreditations (`42` `official_listed`, `4` `needs_review`), `2` admission cycles (`closed`), `57` fee schedules, `62` scholarships.
- **Missing Evidence / Notes:** Reviewer should leave the `4` `needs_review` accreditations in `draft` unless separately verified.
- **Eligible to Enter Formal Review?** **Yes**

### 5. University of Central Punjab (UCP)
- **Institution ID:** `9339d853-e25c-544e-9d9d-0d0038cf5af0` (`slug`: `university-of-central-punjab`, Private, `Lahore`, `Punjab`)
- **Official Source Records:**
  - Website: `http://www.ucp.edu.pk/`
  - HEC Directory Source: `https://www.hec.gov.pk/english/universities/Pages/Punjab/University-of-Central-Punjab.aspx`
- **Evidence Verification Status:** `official_listed`; `fact_verifications` = `official_listed` (`source_id`: `2786d21c-651e-5a7c-951f-cef412a54bd4`, verified `2026-11-27`)
- **Recognition Status:** `HEC` `recognized` (`official_listed`)
- **Outstanding Corrections:** `0` (`PENDING: 0`, `NEEDS_MORE_EVIDENCE: 0`, `DEFERRED: 0`)
- **Publication Gate Results:** Passes base gates (`active`, `official_listed`). Main campus `documented_stage3_main_campus` (`active`). `115` programs, `27` accreditations (`26` `official_listed`, `1` `needs_review`), `2` admission cycles (`1` `closed`, `1` `not_announced`), `80` fee schedules, `8` scholarships.
- **Missing Evidence / Notes:** Leave the `1` `needs_review` accreditation in `draft` unless separately verified.
- **Eligible to Enter Formal Review?** **Yes**

---

## 3. Additional Clean Candidates (Batch 2, `9` Remaining Tier-A Institutions)

After the 5-institution pilot succeeds, 9 additional deep-researched institutions with `0` Stage 9D.1 corrections are ready for formal review: `Air University`, `King Edward Medical University`, `NUML`, `Riphah International University`, `SBBWU Peshawar`, `AJK University of Bhimber`, `UET Peshawar`, `University of Karachi`, and `University of the Punjab`.
