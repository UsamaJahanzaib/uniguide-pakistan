# Stage 9C.1 — KIU Admission Event Validation (`STAGE_9C_1_KIU_ADMISSION_EVENT_VALIDATION.md`)

**Verification Baseline:** `2026-12-03`  
**Official Sources Inspected:**
- `https://admissions.kiu.edu.pk/` (`HTTP 200`, `2026-12-03T23:06:27+05:00`)
- `https://admissions.kiu.edu.pk/announcement/bs-fall-admissions-2026-school-of-computing-and-emerging-technologies-A0WRWR` (`HTTP 200`, `2026-12-03T23:06:27+05:00`)
- `https://hunza.kiu.edu.pk/bs-fall-admissions-2026/` (`HTTP 200`, `2026-12-03T23:06:27+05:00`)
- `https://kgs.kiu.edu.pk/` (`HTTP 200`, `2026-12-03T23:06:27+05:00`)

---

## 1. Classification of the `03–08 December 2026` Window

- **Exact Official Text (`https://admissions.kiu.edu.pk/`, Hero Banner):**
  > `"BS Fall Admissions 2026 First Merit List SCET - 2026 | Fee Submission Window for the First Merit List: 03 December 2026 to 08 December 2026"`
- **Classification:** **Merit-list fee payment after selection** (post-selection admission confirmation for selected candidates), **NOT** an open application submission window.
- **Exact Schedule (`SCET` Announcement Page, Admission Schedule Table):**
  1. Admission Announcement: `17 November 2026`
  2. Last Date for Submission of Applications: `26 November 2026` *(Note: header card also prints `"Deadline: Nov 30, 2026"` — minor internal portal discrepancy preserved)*
  3. Display of Shortlisted Candidates for Interviews: `27 November 2026`
  4. Interviews: `30 November 2026 and 1 December 2026`
  5. Display of 1st Merit List: `2 December 2026`
  6. **Fee Submission Window (1st Merit List):** `03 December 2026 to 08 December 2026`
  7. Display of 2nd Merit List: `7 December 2026`
  8. Display of Final Merit List: `10 December 2026`
  9. Quota / Self-Finance Seats: `10–11 December 2026`
  10. Commencement of Classes: `15 December 2026`
- **Applicable Programs (`5` BS Programs under School of Computing & Emerging Technologies, Main Campus Gilgit):**
  - `BS Computer Science`, `BS Software Engineering`, `BS Artificial Intelligence`, `BS Information Technology`, `BS Data Science`.
- **Reconciliation:** The stored DB row `2026-27: Fall 2026 = open (dl=None)` is **VERIFIED_CONTRADICTORY** — application submission closed (`26` / `30 Nov 2026`), and `03–08 Dec 2026` is strictly fee payment for 1st Merit List selectees.
