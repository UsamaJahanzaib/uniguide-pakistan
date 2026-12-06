# Master Research Plan — Pakistan Higher-Education Dataset

**Purpose:** Build a source-backed, normalized and auditable dataset. This is the research operating procedure for the human team and Google Antigravity agents.

## 1. Research principle
Research the official source first, preserve evidence, normalize only after extraction, and publish only after review. Search snippets, third-party directories, social posts and AI-generated summaries are discovery aids—not sufficient evidence for critical facts.

## 2. Research workstreams

### Workstream A — Institution master register
Source: HEC recognized universities and degree-awarding institutions directory.
Tasks:
1. Open the current HEC recognized institutions directory.
2. Capture every result across all pages, filters and pagination.
3. Preserve exact official display name, province/territory and any available sector, chartering authority, discipline and city fields.
4. Record the source page URL and extraction timestamp.
5. Identify entry type: university, DAI, college, institute, professional body, affiliated provider or other; do not assume based on name.
6. Record any HEC warning, suspension, NOC/admission restriction or illegal-institution notice separately.
7. Reconcile duplicates, spelling variants and renamed institutions without deleting original source text.
8. Do not assume that a directory result means every program or campus is approved.

Deliverables:
- `research/raw/hec_institutions_raw.csv`
- `research/normalized/institutions.csv`
- `research/reports/hec_directory_coverage.md`
- `research/evidence/hec/` containing downloaded official evidence where permitted.

### Workstream B — Campus register
Source: HEC recognized campuses page and relevant regulator notices.
Tasks:
1. Extract every parent institution and campus location.
2. Store campus as a separate entity linked to the parent institution.
3. Distinguish recognized campuses from study centers, affiliated colleges, constituent colleges and teaching sites.
4. Record campus recognition scope and source date.
5. Reconcile campus names and locations with institution websites.
6. Never infer that a campus is recognized because its parent institution is recognized.

Deliverables:
- `campuses.csv`
- `institution_campus_reconciliation.csv`
- `campus_gaps.md`

### Workstream C — Qualification and program register
Sources: HEC Pakistan Qualification Register (PQR), official university program/department pages, prospectuses and official catalogs.
Tasks:
1. Capture qualification title, level, discipline, awarding provider and any identifier available.
2. Check PQR where applicable; record whether a qualification is listed, not listed, unavailable or not yet checked.
3. Identify the institution, campus, department and exact program title.
4. Distinguish a program that exists in a university catalog from a program currently open for admission.
5. Capture mode, duration, credit hours, intake and session only when explicitly published.
6. Preserve exact official eligibility wording and separately normalize it into structured rules.
7. Do not infer accepted FSc groups or equivalence.

Deliverables:
- `qualifications.csv`
- `programs.csv`
- `program_offerings.csv`
- `eligibility_rules.csv`
- `program_research_log.csv`

### Workstream D — Professional accreditation
Research each relevant council independently:
- NCEAC: bachelor-level computing programs; accreditation is program-specific, not institution-wide.
- PEC: engineering programs; capture level/category, campus, program and applicable intake/batch.
- PMDC: medical/dental colleges and qualifications; capture college, program, approved seats and current regulatory notes where published.
- NBEAC: business schools/programs; capture category, program, campus, session and status.
- NACTE: teacher education.
- PCATP: architecture and town planning.
- Pharmacy Council of Pakistan: pharmacy education.
- Pakistan Nursing and Midwifery Council: nursing/midwifery.
- Pakistan Veterinary Medical Council: veterinary education.
- Pakistan Bar Council: legal education.
- Any other statutory/professional regulator applicable to a program.

For each accreditation record capture:
`authority`, `institution`, `campus`, `department`, `program`, `category/level`, `status`, `session_start`, `session_end`, `batch_from`, `batch_to`, `conditions`, `source_url`, `checked_at`.

Do not use “accredited university” as a blanket statement when the council accredits programs.

### Workstream E — Admissions
Source: current official prospectus, admissions portal, department page or official notification.
Capture:
- academic session and intake (Fall/Spring/etc.);
- application open and close dates;
- accepted qualifications and equivalence;
- subject prerequisites;
- minimum marks/CGPA;
- entry test name, weight and minimum score;
- interview/portfolio requirements;
- quota/reserved seats only if officially documented;
- documents required;
- application fee;
- official application URL;
- date last checked.

Expired notices must be stored historically and must not appear as open admissions.

### Workstream F — Fees and total cost
Source: current official fee schedule/prospectus.
Capture each fee component separately:
- admission/one-time fee;
- tuition per credit hour or semester;
- registration/enrollment;
- examination;
- laboratory/studio/clinical;
- security deposit and refundability;
- hostel;
- transport;
- other mandatory charges;
- scholarship/waiver terms.

Store currency, effective session, payment frequency, refundable status and source. Do not calculate a full degree cost unless fee progression and credit load are sufficiently known. Label estimates and assumptions.

### Workstream G — Scholarships and financial aid
Capture provider, scholarship name, type, eligibility, award amount/coverage, duration, renewal conditions, application process, deadline, official source and session. Distinguish university-funded awards from external schemes.

### Workstream H — Facilities and student life
Use official campus sources for hostel, transport, library, labs, disability access, sports, societies, medical facilities and gender-specific facilities. Record availability by campus. Avoid subjective promotional claims.

### Workstream I — Ranking and outcomes
1. Record each ranking as a separate source record with publisher, edition/year, subject/category, methodology URL and rank/score.
2. Do not blend HEC, QS, THE, subject rankings or proprietary UniGuide scores.
3. Do not create “best for” labels from reputation alone.
4. Employment outcomes, salary and placement claims require a defined methodology, sample, date and source. Otherwise omit.

## 3. Research batch strategy
Use a controlled coverage matrix:
- Region: Islamabad Capital Territory, Punjab, Sindh, Khyber Pakhtunkhwa, Balochistan, Azad Jammu & Kashmir, Gilgit-Baltistan.
- Sector: public/private/other or not applicable.
- Institution type: university/DAI/college/institute/other.
- Discipline: broad academic areas.
- Verification state: not started/in progress/evidence collected/needs review/verified/published.

Do not begin by researching only famous institutions. Build the master list from the regulator, then prioritize batches while maintaining a complete coverage ledger.

## 4. Antigravity agent allocation
Antigravity supports multiple agent conversations, but its browser documentation describes one shared live Chrome connection. Therefore:
- Parallelize independent research using separate agent conversations when agents can use separate non-browser sources or work on already downloaded documents.
- Do not run multiple browser agents against the same live Chrome connection simultaneously.
- Assign one browser-research agent at a time, or partition tasks so only one uses the browser.
- Other agents can normalize data, validate CSVs, write schema/tests, or audit evidence locally.
- Each agent must write to a separate output file until a merge/reconciliation step.

Suggested agents:
1. **HEC Register Agent:** institution directory and campuses.
2. **Qualification Agent:** PQR and university programs.
3. **Professional Council Agent:** NCEAC, PEC, PMDC, NBEAC and other councils.
4. **Admissions & Fees Agent:** official prospectuses and session-specific facts.
5. **Data QA Agent:** deduplication, schema validation, missing provenance and contradiction report.
6. **Research Coordinator:** reconcile and approve; never silently overwrite disagreements.

## 5. Research record template
Every record must include:
- `record_id`
- `entity_type`
- `entity_name_as_published`
- `normalized_name`
- `parent_entity_id`
- `campus_id`
- `program_id`
- `source_authority`
- `source_title`
- `source_url`
- `source_publication_date` (if available)
- `retrieved_at`
- `effective_session`
- `fact_scope`
- `extracted_value`
- `normalized_value`
- `verification_status`
- `reviewer`
- `reviewed_at`
- `notes`
- `evidence_file`

## 6. Conflict resolution
When sources conflict:
1. Identify whether they refer to different campuses, intakes, batches or academic sessions.
2. Prefer the legally responsible regulator for recognition/accreditation.
3. Prefer the institution's current official prospectus/notification for admissions and fees.
4. Contact or flag for institutional confirmation if unresolved.
5. Preserve both claims and evidence in a conflict log.
6. Do not publish a definitive value until resolved; display “conflicting official information—verification pending” internally and omit or qualify publicly.

## 7. Research quality gates
A record is not “verified” merely because an agent found a page. The reviewer must confirm:
- source is official and relevant;
- entity identity is correct;
- campus and program scope match;
- academic session/validity is clear;
- extracted value matches source;
- source URL is stable enough to revisit;
- no contradictory official evidence remains unresolved.

## 8. Required research outputs
- Raw source extracts (where legally/permissibly retained).
- Normalized CSV/JSON exports.
- Source register.
- Institution and campus coverage report.
- Program coverage report.
- Accreditation coverage report.
- Admissions/fees freshness report.
- Duplicate and conflict reports.
- Unverified/missing-data report.
- Human review queue.

## 9. Initial official research baseline (27 Nov 2026)
Initial web research located:
- HEC recognized institutions directory, currently indexed as showing 285 results. These results must not be described as 285 universities.
- HEC recognized campus page, currently displaying a total of 151 campuses. Re-extract and verify the live page during research.
- HEC PQR description: qualifications not listed in PQR are stated by HEC as not recognized by HEC.
- NCEAC: accreditation is for specific computing degree programs, not institutions as a whole.
- PEC: accredited engineering program lists are published by level/schedule.
- PMDC: separate public/private medical and dental college listings exist.
- NBEAC: directory includes program, campus/institute, category, session and status fields.

See `OFFICIAL_SOURCE_REGISTER.md` for source URLs and caveats.

## 10. What Antigravity must not do
- Do not fabricate a missing university, program, fee, deadline, scholarship or accreditation status.
- Do not treat search-engine snippets as final evidence.
- Do not assume all campuses or affiliated colleges inherit the university's recognition.
- Do not use a prior-year fee or deadline as current.
- Do not scrape login-protected pages, bypass CAPTCHAs, evade access restrictions or violate terms.
- Do not execute mass scraping without checking robots/terms and reasonable request limits.
- Do not claim the dataset is complete until all pages and records have been counted and reconciled.
