"""Owner-authenticated bulk approval & publication CLI for uniguide_release_preview (SINGLE_OWNER + MFA)."""

import argparse
import getpass
import json
import sys
import uuid
from datetime import datetime, timezone
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import sessionmaker

from app.core.config import extract_database_name, get_settings, is_single_owner_actor
from app.core.security import verify_password, verify_totp_code
from app.models.auth import User
from app.repositories.audit import AuditRepository

PUBLISH_TABLES = [
    ("institutions", "record_id", "operational_status = 'active' AND verification_status = 'official_listed'"),
    ("campuses", "record_id", "operational_status = 'active'"),
    ("programs", "program_id", "verification_status = 'official_listed'"),
    ("program_offerings", "offering_id", "verification_status = 'official_listed'"),
    ("eligibility_rules", "rule_id", "verification_status = 'official_listed'"),
    ("admission_cycles", "cycle_id", "1=1"),
    ("fee_schedules", "schedule_id", "verification_status = 'official_listed'"),
    ("scholarships", "scholarship_id", "1=1"),
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Owner-authenticated national bulk publication.")
    parser.add_argument("--email", required=True, help="Configured SINGLE_OWNER_EMAIL")
    parser.add_argument("--reason", default="Stage 30 owner-authorized national publication", help="Audit reason")
    parser.add_argument("--dry-run", action="store_true", help="Print eligible counts without mutating DB")
    args = parser.parse_args()

    cfg = get_settings()
    db_name = extract_database_name(cfg.database_url)
    if db_name in ("uniguide_test_6b", "uniguide_preview_dev"):
        print(f"ERROR: Refusing to run against protected baseline DB '{db_name}'.", file=sys.stderr)
        return 1

    eng = create_engine(cfg.database_url, pool_pre_ping=True, future=True)
    SessionLocal = sessionmaker(bind=eng, autoflush=False, autocommit=False)

    with SessionLocal() as db:
        actor = db.scalar(select(User).where(User.email.ilike(args.email.strip())))
        if not actor or not is_single_owner_actor(cfg, actor):
            print("ERROR: Actor is not an active MFA-verified SINGLE_OWNER admin.", file=sys.stderr)
            return 1

        if args.dry_run:
            counts = {}
            for tbl, pk, cond in PUBLISH_TABLES:
                counts[tbl] = db.execute(text(f"SELECT count(*) FROM {tbl} WHERE publication_state != 'published' AND ({cond})")).scalar()
            counts["review_proposals_pending"] = db.execute(text("SELECT count(*) FROM review_proposals WHERE proposal_state IN ('submitted','in_review')")).scalar()
            print("DRY_RUN_ELIGIBLE:", json.dumps({"database": db_name, "owner": actor.email, "counts": counts}, indent=2))
            return 0

        pw = getpass.getpass("Confirm owner password: ")
        totp = getpass.getpass("Enter current 6-digit TOTP MFA code: ")
        if not verify_password(pw, actor.password_hash):
            print("ERROR: Invalid owner password.", file=sys.stderr)
            return 1
        if not actor.totp_secret_encrypted or not verify_totp_code(actor.totp_secret_encrypted, totp.strip()):
            print("ERROR: Invalid TOTP MFA code.", file=sys.stderr)
            return 1

        now = datetime.now(timezone.utc)
        # 1. Approve pending national review_proposals
        prop_res = db.execute(text("""
            UPDATE review_proposals
            SET proposal_state = 'approved',
                reviewed_by = COALESCE(reviewed_by, :uid),
                reviewed_at = COALESCE(reviewed_at, :now),
                approved_by = :uid,
                approved_at = :now,
                governance_policy = 'SINGLE_OWNER'
            WHERE proposal_state IN ('submitted', 'in_review')
        """), {"uid": actor.user_id, "now": now})

        # 2. Publish all validated records atomically
        published_counts = {}
        for tbl, pk, cond in PUBLISH_TABLES:
            res = db.execute(text(f"""
                UPDATE {tbl}
                SET publication_state = 'published',
                    governance_policy = 'SINGLE_OWNER',
                    submitted_by = COALESCE(submitted_by, :uid),
                    submitted_at = COALESCE(submitted_at, :now),
                    approved_by = :uid,
                    approved_at = :now,
                    published_at = :now
                WHERE publication_state != 'published' AND ({cond})
            """), {"uid": actor.user_id, "now": now})
            published_counts[tbl] = res.rowcount

        AuditRepository(db).log_event(
            actor_id=actor.user_id,
            actor_role=actor.role,
            action="PUBLISH",
            entity_type="national_directory_batch",
            entity_id=uuid.uuid4(),
            metadata={
                "database": db_name,
                "governance_policy": "SINGLE_OWNER",
                "mfa_reauthenticated": True,
                "reason": args.reason,
                "proposals_approved": prop_res.rowcount,
                "published_counts": published_counts,
            },
        )
        db.commit()
        print("BULK_PUBLISH_COMPLETE:", json.dumps({"database": db_name, "proposals_approved": prop_res.rowcount, "published_counts": published_counts}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
