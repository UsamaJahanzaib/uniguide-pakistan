# System Architecture — UniGuide Pakistan

## 1. Architecture goals
- Strong data integrity and provenance.
- Clear separation between public web, API, research/admin operations and AI.
- Scalable search and filtering without premature infrastructure.
- Auditable data updates.
- Secure handling of student profiles.
- AI must not become the system of record.

## 2. Recommended stack
### Frontend
- Next.js App Router + TypeScript.
- Tailwind CSS.
- Accessible component system such as shadcn/ui.
- Server Components for public SEO pages; Client Components only for interactive features.
- Zod or equivalent runtime validation for client-side forms.

### Backend
- FastAPI + Python.
- Pydantic request/response models.
- SQLAlchemy 2.
- Alembic migrations.
- REST API with OpenAPI documentation.

### Database
- PostgreSQL.
- UUID identifiers.
- Normalized schema described in `UNIVERSITY_DATA_SCHEMA.md`.
- Use JSONB only for genuinely variable structured data (e.g. subject combinations), not as a substitute for relational modeling.

### Search
- Start with PostgreSQL full-text search, trigram similarity and indexed filters.
- Consider Meilisearch/OpenSearch only after measuring search quality/scale needs.

### Background processing
- Start with scheduled jobs appropriate to deployment.
- Add Redis + worker (Celery/RQ/Arq) only when ingestion, reminders or refresh jobs justify it.

### AI
- RAG over approved structured records and selected official documents.
- Retrieval must filter by current status, academic session, campus and program.
- LLM generates explanation; database and source evidence remain authoritative.
- Do not let the LLM write directly to verified records.

### Hosting
- Frontend: Vercel or equivalent.
- Backend/database: managed cloud or VPS with production backups and monitoring.
- Separate staging and production environments.
- Store secrets in environment/secret manager, never in repository.

## 3. Logical architecture
```mermaid
flowchart TD
  U[Students and Parents] --> WEB[Next.js Web App]
  ADM[Research/Admin Users] --> WEB
  WEB --> API[FastAPI API]
  API --> DB[(PostgreSQL)]
  API --> SEARCH[PostgreSQL Search]
  API --> CACHE[Optional Redis]
  API --> RAG[AI Retrieval Service]
  RAG --> DB
  RAG --> DOCS[Approved Source Documents]
  RESEARCH[Research/Import Pipeline] --> REVIEW[Review and Approval Queue]
  REVIEW --> DB
  REG[HEC, PQR, Councils, Universities] --> RESEARCH
  JOBS[Scheduled Freshness Jobs] --> REVIEW
```

## 4. Service boundaries
- Public web: discovery, profile, comparison and student journeys.
- API: authorization, validation, business logic and query interfaces.
- Research ingestion: source collection, parsing, normalization and import staging.
- Admin/review: evidence, conflicts, verification and publication.
- AI retrieval: read-only retrieval from approved records.
- Notifications: reminders and admission alerts (later).

## 5. Data ingestion lifecycle
1. Discover official source.
2. Fetch manually or through permitted automated method.
3. Store raw evidence and metadata.
4. Parse into staging records.
5. Normalize names and identifiers.
6. Run schema and duplicate checks.
7. Compare against existing records.
8. Human review.
9. Publish transactionally.
10. Record audit log and next review date.

Never ingest directly into production verified tables from an LLM response.

## 6. API design (illustrative)
- `GET /api/v1/institutions`
- `GET /api/v1/institutions/{slug}`
- `GET /api/v1/campuses/{id}`
- `GET /api/v1/programs`
- `GET /api/v1/program-offerings/{id}`
- `GET /api/v1/program-offerings/{id}/eligibility`
- `POST /api/v1/eligibility/check`
- `GET /api/v1/compare`
- `GET /api/v1/admissions`
- `GET /api/v1/scholarships`
- `GET /api/v1/sources/{id}`
- Admin endpoints under `/api/v1/admin/*`.

Use pagination, stable sorting, filtering validation and consistent error responses.

## 7. Security
- Role-based access for research, review, publishing and administration.
- MFA for privileged accounts where available.
- Password hashing using a modern algorithm.
- Rate limiting and abuse protection.
- Strict CORS and CSRF strategy appropriate to auth design.
- Validate and sanitize imported content.
- Protect admin endpoints.
- Audit every critical data change.
- Do not expose private researcher notes or user PII through public APIs.
- Backups and restore tests.

## 8. AI/RAG safeguards
- Retrieve only published/approved facts.
- Include source URL, title, session and verification timestamp in context.
- Prefer structured database facts for numeric and eligibility answers.
- Use documents for explanation/context, not to override structured facts.
- Return “not enough verified information” when retrieval is insufficient.
- Never infer current status from an expired source.
- Never state an admission result as guaranteed.
- Record retrieval IDs for debugging and audit.
- Do not train or fine-tune on student personal data without a lawful, explicit basis.

## 9. Testing strategy
- Unit tests: eligibility rules, fee calculations, status logic, recommendation filters.
- Integration tests: API/database, migrations, role permissions.
- Data tests: duplicates, missing provenance, invalid dates, percentages, session mismatch.
- E2E: search → profile → compare; degree → eligibility; admin import → review → publish.
- Accessibility: automated checks plus manual keyboard/screen-reader review.
- Performance: representative directory and search loads.
- Security: dependency scanning, secret scanning and authorization tests.

## 10. Build order
1. Repository inspection and architecture decision record.
2. Database schema and migrations.
3. Admin/research data workflow.
4. Read-only public APIs.
5. Search and directory UI.
6. Institution/campus/program pages.
7. Comparison and eligibility.
8. Admissions/fees/scholarships.
9. AI assistant.
10. Production hardening.
