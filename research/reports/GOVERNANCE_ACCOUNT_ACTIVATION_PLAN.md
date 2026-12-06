# Governance Account Activation Plan (Stage 22)

**Date:** 2026-12-06  
**Inspected Database:** `uniguide_test_6b` (`users` table, read-only).

---

## 1. Current Governance User State
- **`researcher`:** `7` accounts — **all `is_active = false`**.
- **`reviewer`:** `7` accounts — **all `is_active = false`**.
- **`admin` (Final Approver):** **`0` accounts**.
- **Active Governance Users:** **`0`**.

---

## 2. Controlled Activation Requirements (No Arbitrary Accounts Created)
1. **No Synthetic Credentials in Production:** `stage21_*@uniguide.pk` accounts exist solely in `uniguide_staging_s21` and `uniguide_pytest_isolated` and must never be used in production.
2. **Explicit Owner Authorization Required Before Activation:**
   - Owner must designate named human individuals for each of the **3 distinct roles** (`researcher`, `reviewer`, `admin`) using verified organizational email addresses (non-reserved TLDs, valid `EmailStr`).
   - Minimum staffing to satisfy Stage 21 `TWO_PERSON_VIOLATION` + `SEPARATE_APPROVER_REQUIRED`: at least **1 active `researcher`**, **1 active `reviewer`**, and **1 distinct active `admin`** (ideally 2+ per role for operational resilience).
3. **Credential Hygiene:** Passwords must be set by each user via secure out-of-band onboarding / password reset (`Argon2` hashed via `hash_password()`); never store plaintext passwords in repo files or logs; enable MFA (`mfa_enabled = true`) for `reviewer` and `admin` roles before production launch.
