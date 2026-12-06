# Stage 9B — JWT & Secret Management (`STAGE_9B_SECRET_MANAGEMENT.md`)

**Date:** 2026-12-03  
**Files Modified:** [config.py](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/app/core/config.py), [.env.example](file:///c:/Users/USAMA/Desktop/UniGuide-%20Project/UniGuide_Pakistan_Project/backend/.env.example)

---

## 1. Controls Implemented

1. **Production Secret Guard (`Settings.validate_production_security`):**
   - When `APP_ENV=production`, startup validates `JWT_SECRET_KEY` and raises `ValidationError` if:
     - The secret is empty/missing.
     - The secret matches any known development/default/test placeholder in `INSECURE_JWT_SECRETS`.
     - The secret length is `< 32` characters.
2. **Environment Separation:** `development` and `production` configurations are strictly separated via `APP_ENV`, `.env` injection, and explicit `.env.example` templates with zero hardcoded production secrets.
3. **Refresh Token Security:** Unchanged (SHA-256 hashed refresh tokens, rotation, revocation, and reuse detection preserved).

---

## 2. Test Results

| Test Case | Expected | Observed | Status |
| --- | --- | --- | --- |
| `app_env="production"`, missing secret (`""`) | Startup rejected (`ValidationError`) | `prod_missing_rejected: true` | **PASS** |
| `app_env="production"`, dev default secret | Startup rejected (`ValidationError`) | `prod_default_dev_rejected: true` | **PASS** |
| `app_env="production"`, short secret (`"too-short"`) | Startup rejected (`ValidationError`) | `prod_short_rejected: true` | **PASS** |
| `app_env="production"`, valid `>= 32`-char secret | Accepted | `prod_valid_accepted: true` | **PASS** |
| `app_env="development"`, default secret | Accepted for local dev | `dev_default_accepted: true` | **PASS** |

---

## 3. Secret Rotation & Recovery Procedure

1. **Planned Rotation:**
   - Generate a new cryptographically random `>= 32`-byte secret (e.g., `openssl rand -hex 32`) in the deployment secret manager.
   - Update `JWT_SECRET_KEY` in the production environment and perform a rolling restart of API workers.
   - Existing short-lived access tokens (`15` min TTL) expire naturally; users re-authenticate or refresh if needed.
2. **Emergency Compromise Recovery:**
   - Immediately rotate `JWT_SECRET_KEY` and restart all API workers (invalidating all active JWTs immediately).
   - Revoke active `refresh_tokens` rows (`UPDATE refresh_tokens SET revoked_at = NOW() WHERE revoked_at IS NULL`) using a privileged DBA/maintenance connection.
   - Audit `audit_events` for unauthorized actions during the exposure window.
