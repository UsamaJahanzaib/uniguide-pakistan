# Stage 6A.1 — Administrative, Security & Publication Workflow Schema (Task 4)

## 1. Core Auth & Audit Tables (PostgreSQL DDL Specification)

```sql
CREATE TABLE users (
    user_id UUID PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL, -- Argon2id
    role TEXT NOT NULL CHECK (role IN ('researcher', 'reviewer', 'admin')),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    mfa_enabled BOOLEAN NOT NULL DEFAULT FALSE,
    totp_secret_encrypted TEXT,
    failed_login_attempts SMALLINT NOT NULL DEFAULT 0,
    locked_until TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE user_sessions (
    session_id UUID PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
    refresh_token_hash TEXT NOT NULL UNIQUE, -- SHA-256 of opaque refresh token
    expires_at TIMESTAMPTZ NOT NULL,
    revoked_at TIMESTAMPTZ,
    revoked_reason TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_user_sessions_active ON user_sessions(user_id) WHERE revoked_at IS NULL;

CREATE TABLE audit_events (
    event_id UUID PRIMARY KEY,
    actor_id UUID REFERENCES users(user_id),
    actor_role TEXT NOT NULL,
    action TEXT NOT NULL CHECK (action IN ('LOGIN_SUCCESS', 'LOGIN_FAIL', 'LOGOUT', 'SESSION_REVOKE', 'SUBMIT', 'APPROVE', 'REJECT', 'SUPPRESS', 'ROLE_CHANGE')),
    entity_type TEXT,
    entity_id UUID,
    ip_hash TEXT,
    user_agent TEXT,
    metadata JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_audit_events_actor_time ON audit_events(actor_id, created_at DESC);
```

## 2. Publication Workflow Columns & Two-Person DB Constraint

Applied to every publishable entity table (`institutions`, `campuses`, `programs`, `program_offerings`, `eligibility_rules`, `admission_cycles`, `fee_schedules`, `scholarships`, `program_accreditations`, `qualifications`):
```sql
    publication_state TEXT NOT NULL DEFAULT 'draft'
        CHECK (publication_state IN ('draft', 'pending_review', 'published', 'rejected', 'suppressed')),
    submitted_by UUID REFERENCES users(user_id),
    approved_by UUID REFERENCES users(user_id),
    submitted_at TIMESTAMPTZ,
    approved_at TIMESTAMPTZ,
    published_at TIMESTAMPTZ,
    CONSTRAINT chk_two_person_approval
        CHECK (submitted_by IS NULL OR approved_by IS NULL OR submitted_by <> approved_by)
```

## 3. PostgreSQL Role Grants & Transaction Boundaries
- **Public Read-Only Role (`uniguide_public_ro`):**
  ```sql
  REVOKE ALL ON ALL TABLES IN SCHEMA public FROM uniguide_public_ro;
  GRANT SELECT ON
      published_institutions, published_campuses, published_programs,
      published_program_offerings, published_accreditations,
      published_current_admissions, published_historical_admissions,
      published_current_fee_schedules, published_historical_fee_schedules,
      published_scholarships
  TO uniguide_public_ro;
  ```
- **Transaction Boundary for Approval:** Inside a single `BEGIN ... COMMIT` transaction:
  1. Verify actor role ∈ `('reviewer', 'admin')` AND `actor_id <> row.submitted_by`.
  2. Update entity (`publication_state = 'published'`, `approved_by = actor_id`, `approved_at = NOW()`, `published_at = NOW()`).
  3. Insert immutable `fact_verifications`, `change_log`, and `audit_events` rows atomically.
