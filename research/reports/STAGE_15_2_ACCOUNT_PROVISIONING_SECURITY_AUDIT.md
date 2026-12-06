# Stage 15.2 — Account Provisioning & Security Audit (`STAGE_15_2_ACCOUNT_PROVISIONING_SECURITY_AUDIT.md`)

**Project:** UniGuide Pakistan  
**Stage:** 15.2 — Controlled Publication Workflow Readiness (Read-Only Audit)  
**Date:** 2026-12-05  

---

## 1. Auth & Authorization Architecture Verified

- **User Model ([auth.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/models/auth.py#L13-L28)):** Roles constrained by `chk_users_role` to `('researcher', 'reviewer', 'admin')`; supports `is_active`, `mfa_enabled`, `totp_secret_encrypted`, `failed_login_attempts`, `locked_until`.
- **Password & Token Security ([security.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/security.py#L18-L80)):** Argon2id (`PasswordHasher()`), short-lived JWT access tokens, opaque SHA-256 refresh tokens with DB-backed rotation & reuse detection (`TOKEN_REUSE_DETECTED`), and TOTP MFA (`pyotp`).
- **Endpoint Enforcement ([deps.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/api/v1/deps.py#L18-L42)):** `get_current_user` rejects missing/invalid JWTs and inactive users (`not user or not user.is_active` -> `401`). `require_roles(...)` enforces RBAC (`403`).
- **Two-Person Separation ([publication.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/services/publication.py#L60-L87)):**
  - `submit`: `researcher`, `reviewer`, or `admin`.
  - `approve` / `publish`: `reviewer` or `admin` **only**, and `entity.submitted_by == actor.user_id` raises `TWO_PERSON_VIOLATION` (`403`).
  - Same check applies to `transition_revision` (`rev.submitted_by == actor.user_id` -> `403`).
  - No alternative endpoint exists to bypass two-person separation (`admin_publication.py` routes all transitions through `PublicationService`).

---

## 2. Investigation of the 14 Inactive User Accounts

Inspection of `users` in `uniguide_test_6b` confirmed:
- **Count & Roles:** `14` users total (`7` `researcher`, `7` `reviewer`, `0` `admin`), **all `14` with `is_active = False`**.
- **Identity & Origin:** All `14` accounts use synthetic test-run emails (`stage8a-res-<hex>@uniguide.pk` with `mfa_enabled = False`, and `stage8a-rev-<hex>@uniguide.pk` with `mfa_enabled = True`), created across 7 Stage 8A/8B integration test runs on `2026-12-02` and `2026-12-03` and deactivated afterward.
- **Conclusion:** They are **Stage 8A automated test artifacts**, not operational human accounts. They should remain inactive and must **not** be reused for real publication operations.

---

## 3. Gap Identified: No Existing Provisioning CLI or Bootstrap Endpoint

Codebase search across `backend/` confirmed:
- There is **no** CLI script, Alembic seed, or admin API endpoint for creating users, activating accounts, or assigning roles (even though `AuditEvent` includes `'ROLE_CHANGE'` in `chk_audit_events_action`).
- The application **can** securely operate its publication workflow without a permanently privileged default admin account: `submit` only requires `researcher`, and `approve`/`publish` only require `reviewer` (`admin` is only needed for `GET /api/v1/admin/jobs`).

---

## 4. Recommended Secure Provisioning Procedure (For Separate Authorization)

1. **Minimal Tooling Addition (Proposed for Stage 15.3):** Add a dedicated CLI management command (e.g., `backend/app/cli/provision_user.py`) runnable only by an operator with direct host/environment access (never exposed as an unauthenticated HTTP route, and never using hardcoded passwords).
2. **Two Distinct Operational Identities:**
   - **Researcher (`role = 'researcher'`):** Submits verified records (`draft` -> `submitted`); cannot approve or publish.
   - **Reviewer (`role = 'reviewer'`):** Independently reviews, approves, and publishes (`submitted` -> `approved` -> `published`); **TOTP MFA (`mfa_enabled = True`) mandatory** for reviewer/admin accounts.
3. **Credential Hygiene:** Prompt interactively via `getpass` (or read from ephemeral secret-manager stdin), hash with `hash_password()` (Argon2id), never log plaintext passwords or TOTP secrets, and never store credentials in source code, `.env.example`, reports, or Git.
4. **Auditable Provisioning:** Every account creation, activation, or role change must write an append-only `audit_events` row (`action = 'ROLE_CHANGE'`, `entity_type = 'user'`, `entity_id = user.user_id`, `metadata = {"role": ..., "is_active": ...}`).
5. **Environment Separation:** Keep `stage8a-*@uniguide.pk` test accounts permanently `is_active = False` and separate development/staging accounts from production identities.
