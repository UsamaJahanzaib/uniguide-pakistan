# Functional Requirements — UniGuide Pakistan

## 1. Global requirements
- Responsive on mobile, tablet and desktop.
- Accessible keyboard navigation, visible focus, semantic headings and sufficient contrast.
- SEO-friendly server-rendered public pages.
- Fast search and filter interactions.
- Clear empty, loading, error and stale-data states.
- Source attribution and last-verified date for critical data.
- No fabricated seed data in production.
- Analytics must respect privacy and consent requirements.

## 2. Homepage
Must include:
- Clear value proposition.
- Search by university, campus, degree or subject.
- Quick routes: explore universities, explore degrees, compare, admissions, scholarships.
- Region and discipline discovery.
- Data coverage and methodology link.
- Current admissions only when verified.
- No unsupported “top universities” carousel.

Acceptance:
- A new visitor can begin a university or degree search immediately.
- Homepage claims link to a source or are clearly editorial.

## 3. Institution directory
Filters:
- Province/territory and city.
- Public/private/other.
- Institution type.
- Discipline/program availability.
- Recognition state.
- Delivery mode where relevant.

Requirements:
- Search aliases and common abbreviations.
- Distinguish institution types.
- Pagination and stable sort.
- Do not display a result as “HEC recognized” without a current recognition record.

## 4. Institution profile
Sections:
- Overview and legal/official name.
- Sector and institution type.
- Location and campuses.
- Faculties/departments.
- Programs offered.
- Recognition records.
- Official contact and website.
- Facilities where verified.
- Fees/admissions/scholarships where available.
- Sources and last updated information.

Acceptance:
- Campuses are individually listed and linked.
- A campus status cannot be inherited from the parent without evidence.

## 5. Campus profile
- Campus name, parent institution, address, city and map.
- Recognition status and evidence.
- Programs offered at that campus.
- Campus-specific fees, admission cycle and facilities.
- Clear distinction between campus, affiliated college and study center.

## 6. Degree explorer
- Search by degree title, discipline, level and career interest.
- Explain degree, duration and typical study content using reviewed editorial content.
- Show actual institution/campus offerings.
- Show eligibility requirements by offering and session.
- Show professional accreditation where applicable.
- Show career pathways as guidance, not guaranteed outcomes.

## 7. Program offering page
- Exact official program name and award.
- Institution, campus, department.
- Duration, mode, intake.
- Current/historical offering status.
- Eligibility by session.
- Entry test and formula.
- Fee schedule.
- Accreditation scope and validity.
- Official application link.
- Sources and review dates.

## 8. Comparison
- Compare 2–4 institutions or, preferably, specific program offerings.
- Fields: campus, sector, program, eligibility, accreditation, fee components, duration, location, scholarship and admission status.
- Show “not available” for missing data.
- Do not treat missing values as zero.
- Explain differences in academic session and fee basis.

## 9. Eligibility checker
Inputs:
- Qualification type and board/system.
- Subject group and subjects.
- Marks/percentage/grade.
- Entry-test score if available.
- Desired program and location.

Results:
- Meets published minimum.
- Conditional.
- Does not meet published minimum.
- Insufficient data.

Must show each rule, applicant value, source and session. Must say it is not an admission guarantee.

## 10. Fees and cost estimator
- Display each component and billing basis.
- Allow user to select hostel/transport only if official prices exist.
- Calculate first-year estimate only with explicit assumptions.
- Display refundable deposits separately.
- Display session and last verified date.
- Never extrapolate a full degree total from one semester without disclosing the assumption.

## 11. Scholarships
- Search by institution, degree, type and eligibility.
- Show coverage, conditions, deadline, status and official link.
- Expired awards remain historical, not “open.”
- No guarantee of award.

## 12. Admissions calendar
- Calendar/list views.
- Filter by city, institution, degree, session and open/closing soon.
- Show timezone (Pakistan Standard Time) and source.
- Expire automatically after deadline, but retain historical record.
- Do not label a deadline current without a session.

## 13. AI student guidance
- Ground answers in approved data.
- Provide citations/source links and session.
- Explain why a recommendation matches.
- Ask for missing details one at a time where practical.
- Clearly distinguish facts, estimates and guidance.
- Abstain when sources are absent or contradictory.
- Log retrieval references for audit; protect personal student data.

## 14. Student dashboard (later phase)
- Profile and academic background.
- Saved institutions/programs.
- Comparison lists.
- Admission reminders.
- Application checklist.
- Data deletion/export controls.

## 15. Admin/research console
Roles:
- Admin.
- Researcher.
- Reviewer.
- Editor/publisher.
- Read-only auditor.

Functions:
- CRUD for institutions, campuses, programs and offerings.
- Import CSV with validation and preview.
- Evidence/source attachment.
- Review queue.
- Duplicate resolution.
- Conflict management.
- Session expiry and freshness alerts.
- Change history.
- Publish/unpublish controls.
- Coverage dashboard.
- Export audit and research reports.

## 16. Data quality dashboard
Show:
- Institution coverage by region/type/sector.
- Campus verification coverage.
- Program coverage by discipline.
- Records without sources.
- Stale records.
- Conflicts.
- Unreviewed submissions.
- Accreditation records expiring soon.
- Current admission deadlines.

## 17. Non-functional requirements
- Security: OWASP-aligned controls, secure authentication, role-based authorization, rate limiting, input validation, secrets management.
- Privacy: collect minimal student profile data; provide consent and deletion pathways.
- Performance: paginate lists, index common filters, cache only safe public data.
- Reliability: database backups, migration discipline, monitoring and error reporting.
- Maintainability: typed API contracts, linting, tests, documented environment.
- Accessibility: target WCAG 2.2 AA where practical.
- SEO: metadata, canonical URLs, sitemap, robots policy and structured data where valid.

## 18. MVP acceptance checklist
- [ ] No hardcoded fake university or fee data.
- [ ] Institution/campus/program are distinct entities.
- [ ] Directory filters work with real database records.
- [ ] Detail pages show source and freshness.
- [ ] Accreditation is scoped to program/campus/batch where applicable.
- [ ] Missing data is clearly represented.
- [ ] Comparison handles missing and non-comparable values.
- [ ] Eligibility checker explains every rule.
- [ ] Admin can create/edit/review/publish records.
- [ ] Automated tests cover core logic and API permissions.
- [ ] E2E tests cover major student journeys.
- [ ] Responsive and accessibility checks completed.
