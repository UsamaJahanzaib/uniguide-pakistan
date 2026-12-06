# UniGuide Pakistan — Project Documentation

**Project status:** Product specification and research operating pack  
**Prepared:** 27 November 2026  
**Working product name:** UniGuide Pakistan (provisional; perform name/domain/trademark checks before launch)

## What this project is
A trustworthy, nationwide higher-education discovery and decision-support platform for Pakistan. It helps students explore institutions, campuses, degree programs, admission requirements, fees, scholarships, accreditation, and career pathways.

The platform is not merely a directory. Its core value is **accurate, sourced, dated, campus-specific and program-specific information**, presented in a way students can compare and act on.

## Documents
1. `PROJECT_PROPOSAL.md` — vision, users, scope, product principles and success criteria.
2. `MASTER_RESEARCH_PLAN.md` — research workflow and Antigravity research assignments.
3. `UNIVERSITY_DATA_SCHEMA.md` — relational data model and field-level requirements.
4. `DATA_VERIFICATION_RULES.md` — source hierarchy, verification statuses, freshness and publication gates.
5. `FEATURE_REQUIREMENTS.md` — functional requirements and acceptance criteria.
6. `SYSTEM_ARCHITECTURE.md` — recommended technical architecture and implementation constraints.
7. `UI_UX_GUIDELINES.md` — premium design system and page-level UX.
8. `ANTIGRAVITY_MASTER_PROMPT.md` — operating instructions and staged prompts for Google Antigravity.
9. `OFFICIAL_SOURCE_REGISTER.md` — official regulatory sources identified during initial research.
10. `RESEARCH_STATUS_AND_GAPS.md` — what is established, what is not yet researched, and what must not be presented as fact.

## How to use this pack
1. Create a new, empty project folder/repository for the website.
2. Extract this documentation pack into the repository root or a `/docs` folder.
3. Open that project in Google Antigravity.
4. Give Antigravity the **Stage 0** instructions in `ANTIGRAVITY_MASTER_PROMPT.md`.
5. Do not ask it to build the complete website until it has completed and reported the research and data-model stages.
6. Review its evidence, source URLs, extracted records, unresolved conflicts and coverage report.
7. Then proceed one implementation stage at a time.

## Critical accuracy notice
This pack is a product and research specification, not a completed national university dataset. Initial official-source research has been performed, but every university, campus, program, fee, admission criterion, scholarship and accreditation record still requires its own evidence and verification. Do not represent incomplete records as comprehensive or verified.

## Proposed initial technology stack
- Frontend: Next.js (App Router), TypeScript
- UI: Tailwind CSS, accessible component primitives (e.g. shadcn/ui)
- Backend: FastAPI, Python
- Database: PostgreSQL
- ORM/migrations: SQLAlchemy 2 + Alembic
- Search: PostgreSQL full-text search initially; evaluate dedicated search only when needed
- Cache/background jobs: Redis + worker only when justified
- AI: retrieval-augmented generation over approved structured records and source documents
- Testing: unit, integration, end-to-end, accessibility, performance and data-quality tests

## Non-negotiable product principles
- Never invent facts, fees, deadlines, rankings, eligibility or accreditation.
- Keep university, campus, college, department, program and qualification entities distinct.
- Institution recognition is not program accreditation.
- A program's status can vary by campus, intake/batch and validity period.
- Every material fact needs provenance: source, date, scope and verification state.
- Show unknown data as unknown; do not silently infer it.
- Recommendations must explain their reasons and must not guarantee admission.
- Sponsored placements must be labelled and must not influence organic recommendation scores.
