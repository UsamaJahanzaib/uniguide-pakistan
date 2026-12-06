# Stage 0 — Workspace and Capability Audit

**Date:** 27 November 2026  
**Project:** UniGuide Pakistan  
**Workspace:** `c:\Users\USAMA\Desktop\UniGuide- Project\UniGuide_Pakistan_Project`  
**Stage Status:** Completed (awaiting user review before Stage 1)

---

## 1. Executive Summary

All 12 existing specification and baseline documents in the workspace were inspected and read in full. The required project directory structure (`docs/`, `research/{raw,evidence,normalized,reports,conflicts,review_queue}/`, `data/seed/`, `backend/`, `frontend/`, `tests/`) has been created without modifying or deleting any existing documentation files and without building any website features.

The environment provides **Antigravity 2.32.1** with a built-in **browser subagent**, **Python 3.12.10**, **Node.js v24.20.0**, and **npm 11.19.0** (`npm.cmd`). Key constraints identified are PowerShell `.ps1` script execution blocking (`npm` vs `npm.cmd`), absence of `git`, `psql`, `docker`, and `pdftotext` on `PATH`, and an empty base Python package environment (`pip 25.0.1` only).

---

## 2. Files Found and Workspace Structure

### 2.1 Existing Project Documents (Workspace Root)
All 12 files were present at the workspace root (all timestamped `2026-11-27 15:28:16`):

| File | Size (bytes) | Lines | Purpose |
|---|---:|---:|---|
| `ANTIGRAVITY_MASTER_PROMPT.md` | 10,395 | 221 | Staged operating instructions and absolute accuracy rules |
| `DATA_VERIFICATION_RULES.md` | 6,914 | 143 | Source tiers, status definitions, freshness targets, publication gate |
| `FEATURE_REQUIREMENTS.md` | 7,255 | 201 | Functional/non-functional requirements and MVP checklist |
| `MASTER_RESEARCH_PLAN.md` | 11,838 | 226 | Workstreams A–I, agent allocation, record template, conflict policy |
| `OFFICIAL_SOURCE_REGISTER.md` | 7,005 | 91 | Baseline regulatory URLs, initial findings, and caveats |
| `PROJECT_PROPOSAL.md` | 9,816 | 206 | Product vision, taxonomy, scope, risks, success criteria |
| `README.md` | 3,896 | 55 | Pack overview, stack summary, non-negotiable principles |
| `RESEARCH_CHECKLIST.csv` | 1,935 | 13 | 12 tracked research workstream rows (all currently `NOT_STARTED`) |
| `RESEARCH_STATUS_AND_GAPS.md` | 3,901 | 64 | Baseline snapshot (285 directory results, 151 campuses) and gaps |
| `SYSTEM_ARCHITECTURE.md` | 5,903 | 150 | Next.js + FastAPI + PostgreSQL + RAG architecture and build order |
| `UI_UX_GUIDELINES.md` | 4,762 | 144 | Visual design system, UX flows, trust badges, accessibility |
| `UNIVERSITY_DATA_SCHEMA.md` | 10,523 | 362 | Normalized PostgreSQL relational model and API response contract |

### 2.2 Directories Created in Stage 0
Created per `ANTIGRAVITY_MASTER_PROMPT.md`:
- `docs/`
- `research/`
  - `research/raw/`
  - `research/evidence/`
  - `research/normalized/`
  - `research/reports/`
  - `research/conflicts/`
  - `research/review_queue/`
- `data/`
  - `data/seed/`
- `backend/`
- `frontend/`
- `tests/`

No production seed files, backend code, or frontend code were created.

---

## 3. Antigravity Version & Browser Capability Status

### 3.1 Installed Antigravity Version
- **Executable:** `C:\Users\USAMA\AppData\Local\Programs\antigravity\Antigravity.exe`
- **Product / File Version:** `2.32.1.0` (`2.32.1`)
- **CLI (`agy`):** Not found on `PATH`.

### 3.2 Browser Capabilities & Settings
- **Built-in `browser` subagent:** Available via `invoke_subagent` (`TypeName: "browser"`, configured to default to `Model: "flash"`). Operates Antigravity's built-in webview browser to navigate live pages, click, fill forms, scroll, inspect rendered DOM/UI, download files into its sandbox, and capture screenshots.
- **`chrome-devtools-plugin`:** Plugin folder and skills exist under `C:\Users\USAMA\.gemini\config\plugins\chrome-devtools-plugin\`, **however direct `mcp_chrome-devtools_*` tools are not exposed in the active tool declarations for this session**. Browser automation will therefore use the built-in `browser` subagent.
- **Web search (`search_web`):** Available for discovery only (not accepted as authoritative evidence without opening the official source).
- **Live runtime verification status:** Not yet executed against `hec.gov.pk` or council portals in Stage 0; live connectivity, dynamic rendering, and pagination behavior on HEC pages will be verified at the start of Stage 1.
- **Concurrency constraint:** Per project rules and Antigravity browser behavior, browser tasks must run **sequentially** (never launch parallel browser subagents against the shared browser session). Parallel subagents may only operate on already-downloaded local files or non-browser normalization/QA tasks.

---

## 4. Terminal & Runtime Capability

- **OS / Shell:** Windows, PowerShell (`run_command`).
- **Python:** `Python 3.12.10` (`C:\Users\USAMA\AppData\Local\Programs\Python\Python312\python.exe`), `py.exe` launcher, `pip 25.0.1`.
  - **Installed third-party packages:** None (`pip list` shows only `pip 25.0.1`). Standard library modules (`csv`, `json`, `urllib.request`, `html.parser`, `xml.etree.ElementTree`, `hashlib`, `sqlite3`, `re`, `pathlib`) are immediately available. A project `.venv` can be created later for `pypdf`/`pdfplumber`, validation scripts, and Stage 5 backend dependencies.
- **Node.js / npm:** `Node v24.20.0`, `npm 11.19.0` (must be invoked as `npm.cmd` because PowerShell execution policy blocks `npm.ps1`).
- **HTTP CLI:** `C:\WINDOWS\system32\curl.exe` available.
- **Tools NOT found on `PATH`:**
  - `git`
  - `psql` (PostgreSQL client/server)
  - `docker`
  - `pdftotext`
  - `rg` (ripgrep)
  - `uv`
  - `agy`

---

## 5. PDF and Download Handling Capability

- **Native PDF & Media Reading:** Antigravity's `read_file` tool natively supports `.pdf`, image, text, video, and audio files directly.
- **Browser Downloads & Screenshots:** The `browser` subagent can download files into its `browser_sandbox` and capture screenshots into the conversation artifact directory; downloaded evidence files and PDFs can be copied into `research/evidence/` and hashed (SHA-256) using Python `hashlib` or PowerShell `Get-FileHash`.
- **Programmatic PDF Extraction:** No CLI PDF parser (`pdftotext`) or Python PDF library (`pypdf`, `pdfplumber`) is currently installed. For Stage 2/3 bulk prospectus or regulator PDF parsing, installing `pypdf` / `pdfplumber` inside an isolated Python virtual environment will be required if `read_file` alone is insufficient for large multi-table PDFs.

---

## 6. Restrictions, Risks, and Operational Constraints

1. **PowerShell Execution Policy:** `.ps1` wrapper scripts (such as `npm.ps1`) fail with `PSSecurityException` (`UnauthorizedAccess`). Use `npm.cmd` or Python/Node directly.
2. **Missing Database & VCS Tooling:** Neither `psql` nor `docker` nor `git` is installed on `PATH`. This does not block Stage 1–3 CSV/evidence research, **but** Stage 4 (staging database import tests) and Stage 5 (PostgreSQL + Alembic + Next.js/FastAPI build) will require PostgreSQL (or user confirmation of an interim SQLite staging check followed by PostgreSQL setup) and Git setup.
3. **No CAPTCHA / Access Control Bypass:** Any site presenting CAPTCHA, login restrictions, robots/terms blocks, or origin blocks must be logged as a limitation with exact URL, timestamp, and affected records, and escalated to an alternate official dataset/page or human research task.
4. **Data Integrity & Taxonomy Rules:**
   - Do not equate HEC's indexed 285 directory results with "285 universities".
   - Keep `institution`, `campus`, `affiliated_college`, `qualification`, `program`, `program_offering`, and `admission_cycle` strictly separate.
   - Never treat institution recognition as program accreditation.
   - Preserve exact official display names alongside normalized names; never delete source rows during deduplication.

---

## 7. Proposed Research Sequence

1. **Stage 1 — Official HEC Master Directory & Campuses Extraction (Next after approval)**
   - Sequentially navigate `https://www.hec.gov.pk/english/universities/pages/recognised.aspx` and `https://www.hec.gov.pk/english/universities/Pages/DAIs/HEC-recognized-Campuses.aspx` via the `browser` subagent (and inspect underlying official pagination/API responses only via permitted browser inspection or official downloads if exposed).
   - Record exact retrieval timestamps, displayed counts, all filter/pagination states, entity classifications (`university`, `degree_awarding_institution`, `college`, `institute`, `classification_pending`, etc.), warnings/restrictions, and parent-campus mappings.
   - Produce:
     - `research/raw/hec_institutions_raw.csv`
     - `research/raw/hec_campuses_raw.csv`
     - `research/normalized/institutions.csv`
     - `research/normalized/campuses.csv`
     - `research/reports/HEC_DIRECTORY_EXTRACTION.md`
     - `research/reports/HEC_CAMPUS_EXTRACTION.md`
     - `research/conflicts/HEC_DUPLICATES_AND_CONFLICTS.csv`
   - Reconcile displayed vs. extracted row counts and stop for Stage 1 review.

2. **Stage 2 — Professional Regulators & Qualifications**
   - Audit PQR, NCEAC, PEC, PMDC, NBEAC, plus NACTE, PCATP, Pharmacy Council of Pakistan, Pakistan Nursing and Midwifery Council, Pakistan Veterinary Medical Council, Pakistan Bar Council, and other relevant statutory councils.
   - Produce per-regulator raw/normalized datasets, regulator reports, and `research/reports/REGULATOR_COVERAGE_MATRIX.csv`.

3. **Stage 3 — Balanced 20+ Institution Pilot**
   - Select at least 20 institutions balanced across all provinces/territories (ICT, Punjab, Sindh, Khyber Pakhtunkhwa, Balochistan, AJK, Gilgit-Baltistan), public/private sectors, and institution/discipline types.
   - Extract campus-mapped programs, offerings, current-session eligibility rules, fee components, scholarships, admission cycles, and regulated-program accreditations with archived evidence.

4. **Stage 4 — Data Quality & Database Readiness Gate**
   - Build Python validation scripts checking schema compliance (`UNIVERSITY_DATA_SCHEMA.md`), FK integrity, duplicates, provenance completeness, session/date validity, percentage/fee bounds, and accreditation scope.
   - Produce conflict/review queues, coverage reports, staging import script, and `research/reports/DATA_READINESS_GATE.md`.
   - Stop for human approval before Stage 5 (website/API architecture & build).

---

## 8. Assumptions

1. Existing root specification files remain in the workspace root alongside the newly created `docs/` folder unless the user instructs moving them into `docs/`.
2. Outbound internet access to `hec.gov.pk`, statutory council websites, and Pakistani university portals is available from the user's machine (to be confirmed in Stage 1).
3. `RESEARCH_CHECKLIST.csv` will be updated as each workstream moves from `NOT_STARTED` to `IN_PROGRESS` / `NEEDS_REVIEW` / `COMPLETED`.
4. Creating a Python `.venv` locally for data-processing/PDF/QA scripts during Stages 1–4 is acceptable without modifying global Python packages (will confirm if any large package installs are needed).

---

## 9. Stage 0 Report Summary (Required Format)

- **Stage and date:** Stage 0 — Workspace and capability audit, 27 November 2026.
- **Exact sources visited:** Local workspace documentation files only (all 12 root files listed in Section 2.1); no external URLs visited in Stage 0.
- **Exact records/pages extracted:** 0 external records extracted (per Stage 0 scope).
- **Counts and pagination reconciliation:** N/A for Stage 0 (`RESEARCH_CHECKLIST.csv` contains 12 workstream rows, all `NOT_STARTED`).
- **Files created/modified:** Created directory tree (`docs/`, `research/{raw,evidence,normalized,reports,conflicts,review_queue}/`, `data/seed/`, `backend/`, `frontend/`, `tests/`) and created `research/reports/STAGE_0_AUDIT.md`. No existing files were modified.
- **Verification status distribution:** 12/12 workstreams in `RESEARCH_CHECKLIST.csv` are `NOT_STARTED`.
- **Data gaps and conflicts:** All national datasets (HEC institutions, HEC campuses, PQR, professional councils, university catalogs, admissions, fees, scholarships) remain unextracted and unverified per `RESEARCH_STATUS_AND_GAPS.md`.
- **Browser/technical limitations:** PowerShell `.ps1` execution policy blocks `npm.ps1` (`npm.cmd` works); `git`, `psql`, `docker`, `pdftotext`, `rg`, `uv`, and `agy` CLI are not on `PATH`; `mcp_chrome-devtools_*` tools are not exposed directly in this session (built-in `browser` subagent is available instead); live browser connectivity to `hec.gov.pk` is not yet runtime-tested.
- **Tests/checks performed and results:**
  - Listed workspace files and confirmed sizes/timestamps (12 files present).
  - Checked runtime binaries: `python` 3.12.10 (pass), `node` v24.20.0 (pass), `npm` via `npm.ps1` (blocked by execution policy), `npm.cmd` 11.19.0 (pass), `curl.exe` (present), `pip` 25.0.1 (only base `pip` installed), `git`/`psql`/`docker`/`pdftotext`/`agy` (not found).
  - Checked `Antigravity.exe` version info: `2.32.1.0` (`2.32.1`).
  - Checked `list_plugin_accounts`: no plugin account sign-ins declared.
  - Verified creation of all required directories.
- **What remains:** User review and approval of this Stage 0 audit before initiating **Stage 1** (live extraction of HEC recognized institutions and HEC recognized campuses).
- **Recommendation:** **Proceed with caveats** to Stage 1 upon user approval. Caveats: (1) live browser behavior on `hec.gov.pk` must be tested sequentially at the start of Stage 1; (2) missing `psql`/`docker`/`git` will need to be addressed before Stage 4/5 staging database and repository milestones.
