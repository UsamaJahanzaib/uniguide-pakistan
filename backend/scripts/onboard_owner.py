"""Interactive CLI for explicit project-owner account onboarding (zero hardcoded identities or passwords)."""

import argparse
import getpass
import sys
import uuid
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.core.config import get_settings
from app.core.security import generate_totp_secret, get_totp_provisioning_uri, hash_password
from app.models.auth import User
from app.repositories.audit import AuditRepository


def main() -> int:
    parser = argparse.ArgumentParser(description="Onboard an explicitly authorized UniGuide governance account.")
    parser.add_argument("--email", required=True, help="Verified organizational email supplied by owner")
    parser.add_argument("--role", required=True, choices=["admin", "reviewer", "researcher"], help="Authorized role")
    parser.add_argument("--database-url", default=None, help="Target database URL (defaults to DATABASE_URL env)")
    args = parser.parse_args()

    pw1 = getpass.getpass("Enter strong password (min 12 chars): ")
    pw2 = getpass.getpass("Confirm password: ")
    if pw1 != pw2 or len(pw1) < 12:
        print("ERROR: Passwords must match and be at least 12 characters.", file=sys.stderr)
        return 1

    dsn = args.database_url or get_settings().database_url
    eng = create_engine(dsn, pool_pre_ping=True, future=True)
    SessionLocal = sessionmaker(bind=eng, autoflush=False, autocommit=False)
    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == args.email.strip()))
        if existing:
            print(f"ERROR: Account {args.email} already exists.", file=sys.stderr)
            return 1
        secret = generate_totp_secret()
        user = User(
            user_id=uuid.uuid4(),
            email=args.email.strip(),
            password_hash=hash_password(pw1),
            role=args.role,
            is_active=True,
            mfa_enabled=False,
            totp_secret_encrypted=secret,
        )
        db.add(user)
        db.flush()
        AuditRepository(db).log_event(
            actor_id=user.user_id,
            actor_role=args.role,
            action="ROLE_CHANGE",
            entity_type="user",
            entity_id=user.user_id,
            metadata={"onboarding": "explicit_owner_cli", "role": args.role},
        )
        db.commit()
        uri = get_totp_provisioning_uri(secret, user.email)
        print(f"Onboarded {user.email} (role={user.role}, mfa_enabled=False until /auth/mfa/verify).")
        print(f"TOTP Provisioning URI: {uri}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
