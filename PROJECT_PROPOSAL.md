# Project Proposal — UniGuide Pakistan

## 1. Executive summary
UniGuide Pakistan is a nationwide education discovery and decision-support platform intended to help students and families make informed higher-education choices. It consolidates structured information about Pakistani universities, degree-awarding institutions, campuses, affiliated colleges (where applicable), programs, admission criteria, fees, scholarships, recognition, professional accreditation and admission cycles.

The product addresses a fragmented information journey: students currently need to search multiple institutional websites, prospectuses, regulator directories and social channels, then manually reconcile conflicting or outdated details.

## 2. Vision
Become a trusted starting point for higher-education decisions in Pakistan: students should be able to move from “What can I study?” to “Which programs and institutions are suitable for me, why, what will they cost, and what should I do next?”

## 3. Mission
Make higher-education information in Pakistan:
- Discoverable in one place.
- Comparable across institutions and campuses.
- Traceable to authoritative sources.
- Understandable to students and parents.
- Updated with explicit academic-session and verification dates.
- Useful for decision-making without pretending to guarantee admission or employment.

## 4. Primary users
- FSc Pre-Medical, Pre-Engineering, ICS, FA and I.Com students.
- A-Level and equivalent qualification holders.
- DAE and other technical qualification holders.
- Students seeking undergraduate, postgraduate and doctoral programs.
- Parents, guardians, school counselors and education advisers.

The initial user journey should prioritize post-intermediate undergraduate discovery, while the data model should support postgraduate and other qualification levels.

## 5. Core user problems
1. University and program information is scattered.
2. Students cannot easily distinguish institution recognition from program accreditation.
3. Admission criteria vary by program, campus, qualification, test and intake.
4. Fees and additional costs are hard to compare.
5. Scholarship information and deadlines are fragmented.
6. “Best university” claims are often generic, subjective or unsupported.
7. Students do not know which alternatives fit their marks, budget and location.
8. Information becomes stale quickly and historic data is often confused with current data.

## 6. Product proposition
A student can:
- Explore institutions by location, sector, discipline and institution type.
- Explore degrees by academic background, subject and career interest.
- Open detailed university, campus and program profiles.
- Compare suitable offerings side by side.
- Check published eligibility against their profile.
- Estimate costs from disclosed fee components.
- Discover scholarships and admission cycles.
- See recognition/accreditation status with scope and validity.
- Receive AI guidance grounded in approved platform data and linked sources.
- Save shortlists and track relevant admission tasks.

## 7. Scope

### 7.1 Initial release (MVP)
- Homepage and global search.
- Institution directory with filters.
- Institution profile pages.
- Campus profiles.
- Degree/program explorer.
- Program-offering pages tied to campus and session.
- Source and verification metadata.
- Basic comparison of 2–4 program offerings.
- Basic eligibility checker using explicit rules.
- Admin research and review interface.
- Responsive, accessible UI.
- SEO-friendly public pages.

### 7.2 Subsequent releases
- Fees and total-cost comparison.
- Scholarships and financial-aid directory.
- Admission calendar and reminders.
- Merit/aggregate calculators using published formulas.
- Student accounts, saved lists and application tracking.
- AI guidance assistant using retrieval over approved data.
- Moderated student reviews.
- Career and degree pathway guides.
- University profile claim/maintenance workflow.
- Mobile applications.

### 7.3 Out of scope until evidence and operations exist
- Guaranteeing admission probability.
- Unverified “best university” rankings.
- Unmoderated reviews presented as facts.
- Automated scraping that violates terms, access controls or applicable law.
- Publishing fees or deadlines inferred from prior years.
- Accepting payments or submitting university applications on a student's behalf.
- Treating all affiliated colleges or study centers as HEC-recognized campuses.

## 8. Institution taxonomy
The product must not equate every HEC directory entry with a university. Support distinct entity types:
- University.
- Degree-awarding institution (DAI).
- University campus.
- Constituent college/school.
- Affiliated college.
- Medical/dental college.
- Professional institute.
- Study center (where relevant, and not automatically treated as a recognized campus).
- Foreign collaboration/affiliated provider, with its own legal and recognition details.

The display taxonomy must follow the relevant authority's classification and legal status. Never flatten all entries into “universities.”

## 9. Core modules
1. Homepage/discovery.
2. Institution directory.
3. Institution and campus profiles.
4. Degree/program explorer.
5. Program-offering detail.
6. Comparison.
7. Eligibility checker.
8. Fees and cost estimator.
9. Scholarships.
10. Admissions calendar.
11. Accreditation and recognition explainer.
12. AI student guidance.
13. Student dashboard.
14. Admin and research operations.
15. Data quality, source management and audit history.

## 10. “Best for” and recommendation philosophy
Do not create one universal ranking. Support discipline-specific comparisons and transparent recommendations. Clearly separate:
- Official ranking data and the issuing organization/year.
- Professional accreditation status.
- Institution recognition.
- Program-level academic indicators.
- Affordability and total cost.
- Location and student preferences.
- Employment outcomes where credible, comparable data exists.
- Student-submitted reviews, clearly labelled and moderated.

A UniGuide recommendation score may be introduced only after a documented methodology, adequate comparable evidence, missing-data treatment, validation and public disclosure. It must never be described as an official HEC ranking.

## 11. Recommendation inputs
- Previous qualification and awarding board/system.
- Subject group/subjects.
- Marks, percentage or grades.
- Desired discipline/program.
- Entry-test score where available.
- Preferred cities/provinces.
- Public/private preference.
- Budget and willingness to relocate.
- Study mode and accommodation needs.

Output categories:
- Meets published minimum (not an admission guarantee).
- Conditional: test, subject equivalence or missing evidence required.
- Does not meet published minimum.
- Insufficient current data to assess.

Always show the exact rule and source behind each eligibility result.

## 12. Data quality as the differentiator
Every material fact should carry:
- Source organization and URL.
- Source document/page title.
- Collection date.
- Last verified date.
- Applicable academic session.
- Effective-from/effective-to dates when available.
- Campus/program/batch scope.
- Verification status.
- Reviewer and change history.

The public interface must expose the “last checked” date and source link for critical facts.

## 13. Business model
Keep core discovery, recognition and essential student information free. Potential future revenue:
- Clearly labelled sponsored listings.
- University profile management services.
- Premium planning tools.
- Test-preparation partnerships.
- Relevant advertising.
- Aggregated, privacy-preserving analytics.

No institution may buy a higher organic ranking or alter independent eligibility/accreditation facts.

## 14. Success metrics
- Number and percentage of target institutions with verified master records.
- Percentage of active campuses with verified campus records.
- Percentage of listed programs with current source-backed offerings.
- Percentage of critical facts with source and freshness metadata.
- Stale/expired record rate.
- Search-to-shortlist conversion.
- Comparison usage.
- Eligibility result explanation coverage.
- Student satisfaction and correction resolution time.
- Data error rate from audits.

## 15. Launch strategy
Start with a controlled, well-researched release across all provinces and territories rather than pretending to have complete national coverage. The launch should disclose coverage and gaps. Expand by region, discipline and institution type using a repeatable research pipeline.

## 16. Risks and mitigations
| Risk | Mitigation |
|---|---|
| Outdated fee/admission information | Academic-session fields, expiry rules, reminders and re-verification |
| Confusing institution recognition with program accreditation | Separate models and UI indicators |
| Incorrect campus/program mapping | Campus-level offering records and evidence |
| Inconsistent ranking claims | No unsupported ranking; publish methodology |
| AI hallucinations | RAG over approved data; source-grounded answers; abstain on missing facts |
| Scraping blocks or terms restrictions | Prefer official downloads/APIs; manual research fallback; respect site policies |
| Incomplete nationwide coverage | Coverage dashboard and honest labels |
| Commercial influence | Label sponsorship; separate ranking and advertising systems |
| User-submitted misinformation | Moderation and evidence review |

## 17. Definition of success
A student can identify relevant programs, compare campus-specific offerings, understand recognition/accreditation, estimate costs from current disclosed figures and find the official application source—without being misled by unsupported claims.
