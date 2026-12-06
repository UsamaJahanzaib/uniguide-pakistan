# Stage 17.5 — Test & Verification Report

**Date:** 2026-12-05

---

## 1. Build & Static Checks
- **`tsc -b && vite build`:** Passed (`1758` modules transformed, `0` TypeScript errors).
- **`eslint .`:** Passed (`0` errors, `0` warnings).

---

## 2. End-to-End Browser QA (`http://localhost:3000/career-guide`)
Verified by `Stage 17.5 Career Guidance Browser QA` subagent across desktop (`1280x800`) and mobile (`390x844`):
- **Console / Page Errors:** `0`.
- **Step 1–6 Flow:** Loaded `10` qualifications from backend; verified invalid marks (`1200/1100`) blocked with `"Obtained marks cannot exceed total marks."`; valid `880/1100` computed `80.00%`; loaded `25` matching degree titles (`BS Computer Science` — 21 offerings); validated profile (`200 OK`) and submitted (`200 OK`).
- **Results Rendering:** Returned `3` distinct recommendations (`Air University`, `COMSATS University, Islamabad`, `Karakurum International University`) out of `250` evaluated offerings, each displaying `INSUFFICIENT INFORMATION (UNVERIFIED)` (never `ELIGIBLE`), satisfied/unknown/conditional requirement lists, and non-guarantee disclaimer.
- **Compare Integration:** Added 2 universities via **"Add to Compare"**, verified `Compare (2/3)` and side-by-side matrix rendering on `/compare`.
- **Mobile (`390x844`):** `0` horizontal overflow (`375.2px <= 390px`).
- **Minor Pre-Existing Note on `/compare`:** When 2/3 universities are selected, the selector card above the matrix still displays `"Select three universities to start comparing."` while the 2-column matrix renders cleanly below.
