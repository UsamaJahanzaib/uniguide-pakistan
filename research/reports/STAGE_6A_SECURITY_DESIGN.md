# Stage 6A — Security & Administration Design

## 1. Role-Based Access Control (RBAC) Matrix

| Role | Public Read (`published_*`) | Submit Draft / Research | Approve / Reject Publication | Suppress / Flag Unsafe Record | Manage Users & Roles | Trigger Backups / Migrations |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Public (Anonymous)** | Yes | No | No | No | No | No |
| **Researcher** | Yes | Yes | No | No (can flag `needs_review`) | No | No |
| **Reviewer / Approver** | Yes | Yes | **Yes** (cannot self-approve own draft) | **Yes** | No | No |
| **System Admin** | Yes | Yes | Yes | Yes | **Yes** | **Yes** |

## 2. Authentication & Session Security
- Passwords hashed with **Argon2id** (`passlib` / `argon2-cffi`).
- **Dual-Token Model:** 15-minute signed JWT (`RS256` or `HS256` with rotated secrets) + 7-day opaque refresh token stored hashed (SHA-256) in PostgreSQL `user_sessions` (`HttpOnly`, `Secure`, `SameSite=Lax` cookie).
- Brute-force protection: 5 failed logins → exponential backoff + account lock + `audit_events` alert.
- Mandatory MFA (TOTP) for `reviewer` and `admin` roles before production launch.

## 3. Protection Against Unauthorized Publication
1. **Database-Level Isolation:** Public API DB role (`uniguide_public_ro`) is granted `SELECT` **only** on `published_*` views — never `SELECT` on base `institutions`, `campuses`, `program_accreditations`, or `users` tables.
2. **Two-Person Rule:** A `researcher` who submits a record/edit cannot approve their own submission (`submitted_by != approved_by` enforced at service + DB check level).
3. **Mandatory Provenance:** `source_url` (`^https?://`), `retrieved_at`, and `reason` are required on every administrative write.

## 4. Audit Events & Sensitive-Data Handling
- **`audit_events` (Append-Only):** Logs `actor_id`, `role`, `action` (`LOGIN`, `APPROVE`, `SUPPRESS`, `ROLE_CHANGE`, `EXPORT`), `entity_type`, `entity_id`, `ip_hash`, `user_agent`, `created_at`.
- **PII Minimization:** No student PII is collected for public search/comparison; admin user emails/tokens are excluded from all public responses and application logs.

## 5. Backup & Disaster Recovery
- Daily encrypted `pg_dump` + continuous WAL archiving to off-host object storage.
- Monthly automated restore drill into an isolated verification DB (`RPO <= 1 hour`, `RTO <= 4 hours`).
