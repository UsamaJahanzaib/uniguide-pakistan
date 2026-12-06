# Stage 19 — Data Quality & Governance Report (Batches 1–27)

**Date:** 2026-12-06  
**Database Integrity:** `uniguide_test_6b` and `uniguide_preview_dev` remain 100% unmodified (`30,487` rows, `285` `draft` institutions, `0` published).

---

## 1. Key Data Quality & Governance Findings
1. **Conflicting Official Evidence (`2` institutions flagged):**
   - `Al-Karam International Institute, Bhera` (`akii.edu.pk`): Brands itself *"Al-Karam International University"* and lists `Bhera, Islamabad`. DB identity preserved pending human charter verification.
   - `AISMS Karachi` (`aisms.edu.pk/FeeStructure`): `<title>` reads `"Fee Structure 2024-25"` while page heading reads `"Fee Structure 2026-27"`. Flagged `CONFLICTING_OFFICIAL_EVIDENCE`.
2. **Malformed / Placeholder DB Website URLs:**
   - `Benazir Bhutto Shaheed University of Technology & Skill Development, Khairpur Mirs` has `https://www.under%20process.pk/` in `institutions.official_website_url`.
3. **WAF/403 vs Browser Accessibility:**
   - `AWKUM` (`awkum.edu.pk`) returned `403` to automated `urllib`/`httpx`, yet loaded cleanly (`55` programs, Spring 2027 admissions) in headless browser. Similarly, `CUST`, `Ghazi University DG Khan`, and `Indus Valley` returned `403` in Batches 2–27 and should be queued for browser extraction.
4. **Placeholder Copy on Official Sites:**
   - `Ali Institute of Education` lists `3` valid PGD programs alongside `3` unrelated cards containing placeholder healthcare copy (excluded from proposals).
5. **Scanned Fee PDFs & SSL Errors:**
   - `AUST Abbottabad` uses a scanned CamScanner PDF for Oct 2026 fees; `admissions.awkum.edu.pk` failed with `ERR_CERT_AUTHORITY_INVALID`.
