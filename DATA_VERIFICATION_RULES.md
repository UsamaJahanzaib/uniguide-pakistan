# Data Verification Rules and Publication Policy

## 1. Purpose
Protect students from inaccurate or misleading information. This policy applies to staff, researchers, automated agents, AI features and user-submitted corrections.

## 2. Source hierarchy
### Tier 1 — Statutory/regulatory authority
Use for legal recognition, professional accreditation, regulator-issued restrictions, approved seats and regulatory status:
- HEC and PQR.
- NCEAC.
- PEC.
- PMDC.
- NBEAC.
- Other statutory professional councils relevant to the discipline.

### Tier 2 — Institution's current official publication
Use for current program offerings, prospectuses, eligibility, fees, deadlines, scholarships, facilities and contact information:
- Official university website.
- Current prospectus.
- Official admission portal.
- Official fee schedule.
- Official notification signed/issued by the institution.

### Tier 3 — Official government or examination body
Use where relevant for qualification equivalence, board/examination rules, public scholarship schemes and admissions processes.

### Tier 4 — Reputable secondary sources
May help discovery or context, but cannot alone verify critical regulatory, fee, eligibility or deadline facts.

### Tier 5 — User-generated/social content
Reviews and tips only; clearly labelled and moderated. Never use as the sole source for formal eligibility, recognition, accreditation or fee facts.

## 3. Recognition vs accreditation
The platform must explain and display separately:
- HEC institution recognition.
- HEC campus recognition.
- PQR qualification/provider listing.
- Professional program accreditation.
- Permission/approval for a particular intake or batch where relevant.

Do not infer:
- A recognized university means every campus is recognized.
- A recognized campus means every program is accredited.
- A program's historical accreditation guarantees current or future batches.
- A college affiliated with a university is itself an HEC-recognized university.
- A program shown in a prospectus is necessarily open for admission now.

## 4. Status definitions
- `verified`: evidence checked by a reviewer and current for the stated scope/session.
- `official_listed`: appears in an official source, but a current session/scope review is incomplete.
- `needs_review`: source conflict, unclear scope or possible staleness.
- `unverified`: collected but not sufficiently evidenced.
- `disputed`: conflicting authoritative sources remain unresolved.
- `expired`: evidence validity/session has ended; preserve historically but do not present as current.
- `not_checked`: no research performed.
- `not_applicable`: the field does not apply.

Public badges must use plain language and a tooltip/explanation. Avoid a green “verified” badge when only an institution-level fact was checked but a user is viewing a program-level fact.

## 5. Freshness policy
Suggested review intervals (operational targets, not claims that authorities update on these schedules):
| Data | Review target |
|---|---|
| Institution and campus recognition | Every 90 days and after regulator notices |
| Program accreditation | Every 60 days and before relevant admissions guidance |
| Program offering | Each admission cycle or at least every 6 months |
| Eligibility | Each admission cycle |
| Fees | Each academic session and whenever new fee schedule appears |
| Admissions/deadlines | Daily while application is open; otherwise weekly during admission season |
| Scholarships | Weekly while open; monthly for recurring schemes |
| Facilities/contact details | Every 6–12 months |
| Rankings | When a new edition is published |

A record beyond its review target should become `needs_review` or `expired` according to the data type. Do not continue displaying it as current without a warning.

## 6. Required evidence
For every critical field store:
- Source authority.
- Exact source title.
- URL.
- Retrieval timestamp.
- Publication date if available.
- Relevant academic session.
- Campus/program/batch scope.
- Exact extracted text or evidence excerpt.
- Normalized value.
- Reviewer and review timestamp.
- Conflict notes.

Where permitted, retain a PDF/screenshot or downloaded source file and a cryptographic hash. Respect website terms and copyright; do not republish copyrighted prospectus content wholesale.

## 7. Admission and eligibility
- Preserve exact official wording.
- Normalize only after preserving original wording.
- Include applicant category and equivalence requirements.
- Record accepted subject combinations and prerequisites.
- Record test name, minimum score, weighting and formula separately.
- Never infer that a student's marks guarantee admission.
- Distinguish minimum eligibility from competitive merit/closing merit.
- Historical closing merit must be labelled by year, campus, category and program.

## 8. Fees
- Record session and effective dates.
- Separate tuition from one-time, refundable and optional charges.
- Show whether fee is per credit hour, semester, year or one-time.
- State assumptions for any estimated total.
- Do not assume fee remains constant for all semesters.
- Do not compare unlike totals without explaining exclusions.
- If official figures conflict, do not silently choose one.

## 9. Rankings and “best university”
- Store publisher, ranking title, edition, subject/category and methodology.
- Never merge different ranking systems into one official ranking.
- A UniGuide score must have a public methodology and data coverage.
- Missing data must not automatically become a zero.
- Avoid “best” claims without a defensible, current and disclosed basis.
- Label sponsored results separately.

## 10. AI answer policy
The AI assistant must:
- Retrieve only from approved records and documents.
- Cite the relevant university/regulator source in its answer.
- Mention the applicable session and last verification date.
- Say when data is missing or stale.
- Ask for missing student information only when necessary.
- Avoid guaranteeing admission, scholarship awards, accreditation or employment.
- Refuse to infer facts from a similar institution or campus.
- Escalate conflicting records to the review queue.

## 11. User corrections
A user can submit a correction with source URL/evidence. It enters a review queue. It must not overwrite verified facts automatically. Keep submitter details private and maintain an audit trail.

## 12. Publication gate
A critical record may be published as current/verified only if:
1. A relevant authoritative source exists.
2. The source scope matches the exact entity/campus/program/session.
3. The extracted value is accurate.
4. No unresolved authoritative conflict remains.
5. Required fields are populated.
6. A reviewer approves it.
7. A review/expiry date is set.

If these conditions are not met, publish as incomplete with a clear warning or do not display the claim.
