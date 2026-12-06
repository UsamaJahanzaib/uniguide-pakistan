# Stage 9C.1 — Final Report (`STAGE_9C_1_FINAL_REPORT.md`)

**Verification Baseline:** `2026-12-03`  
**Overall Verdict:** **PASS WITH CONDITIONS** (All accessible content independently validated; regulator & UoB HTTPS gaps transparently documented; DB 100% preserved)

---

## 1. Acceptance Criteria Verification

| Criterion | Outcome | Summary |
| --- | --- | --- |
| All `12` AKU fee PDFs inspected | **PASS** | All `12` PDFs (`HTTP 200`, `1` page each) parsed via `pypdf 7.2.0`; full `PKR`/`USD` `2026-2027` & `2027-2028**` tables extracted and reconciled against `20` DB schedules |
| Campus recognition claims resolved with exact HEC evidence | **PASS** | All `5` `main_campus` rows verified against HEC institution pages (`VERIFIED_CONTRADICTORY` vs `unverified` in DB); `AKU London`, `KIU Diamer/Ghizer`, `UET Faisalabad/Narowal` confirmed; `KIU Hunza`, `UET KSK/Rachna`, `UoB Mastung` flagged `REQUIRES_MANUAL_REVIEW`; `NUST Quetta` & `UoB Kharan` retained `restricted` |
| KIU `03–08 Dec 2026` window classified | **PASS** | Confirmed strictly as **1st Merit List SCET fee submission** after `26`/`30 Nov 2026` application close |
| Accreditation claims validated or qualified | **PASS WITH CONDITIONS** | `NBEAC` & `PCATP` `HTTP 200`; `PEC` (`403`), `NCEAC` (`404`), `NAEAC` (`ReadTimeout`), `NACTE` (`525`), `PMDC` (`SSL`) logged `SOURCE_UNAVAILABLE`; zero undated/interim promotions |
| NUST & UET admission dates verified | **PASS** | NUST PhD Spring 2027 (`27 Nov 2026`) & UET ADP Fall 2026 (`24`/`30 Nov 2026`) confirmed **CLOSED**; UET BS & MS Spring 2027 confirmed **OPEN** |
| UoB focused investigation | **PASS** | Tested HTTPS (`WinError 10054`/`ConnectTimeout`), HTTP (`Admissions.php`, `fee-structure/`), `cms.uob.edu.pk/ugso/` (`FALL-2024` banner), and `Prospectus-AI-26.pdf` (`4` pages, no fees); **HOLD** maintained |
| Independent DB preservation confirmed | **PASS** | `uniguide_test_6b` at `0005_stage9b_app_role`, `30,404` rows across `17` tables, `285` `draft` institutions, `0` rows in all `12` `published_*` views |

---

## 2. Deliverables Index (`research/reports/`)

1. [STAGE_9C_1_AKU_FEE_PDF_CONTENT_AUDIT.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_9C_1_AKU_FEE_PDF_CONTENT_AUDIT.md)
2. [STAGE_9C_1_CAMPUS_RECOGNITION_RESOLUTION.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_9C_1_CAMPUS_RECOGNITION_RESOLUTION.md)
3. [STAGE_9C_1_KIU_ADMISSION_EVENT_VALIDATION.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_9C_1_KIU_ADMISSION_EVENT_VALIDATION.md)
4. [STAGE_9C_1_PROFESSIONAL_ACCREDITATION_VALIDATION.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_9C_1_PROFESSIONAL_ACCREDITATION_VALIDATION.md)
5. [STAGE_9C_1_NUST_UET_ADMISSIONS_VALIDATION.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_9C_1_NUST_UET_ADMISSIONS_VALIDATION.md)
6. [STAGE_9C_1_UOB_FOCUSED_INVESTIGATION.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_9C_1_UOB_FOCUSED_INVESTIGATION.md)
7. [STAGE_9C_1_EVIDENCE_RECONCILIATION_REGISTER.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_9C_1_EVIDENCE_RECONCILIATION_REGISTER.md)
8. [STAGE_9C_1_DATABASE_PRESERVATION_AUDIT.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_9C_1_DATABASE_PRESERVATION_AUDIT.md)
9. [STAGE_9C_1_FINAL_REPORT.md](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/research/reports/STAGE_9C_1_FINAL_REPORT.md)

Stopping here for human review before Stage 9D.
