"""Stage 6D.2 Scholarship Nullable is_ongoing, Migration, ETL (226 synthetic rows), and Public API Tests."""

import csv
from datetime import datetime, timezone
import os
import uuid

from alembic import command
from sqlalchemy import select

from app.core.security import hash_password
from app.etl.stage6c_importer import ControlledETLImporter
from app.models.academics import Scholarship
from app.models.auth import User
from app.models.institutions import Institution
from tests.conftest import get_alembic_config


def test_scholarship_true_false_null_and_public_api(client, db_session):
    sub = User(user_id=uuid.uuid4(), email=f"s6d2-sub-{uuid.uuid4().hex[:6]}@u.pk", password_hash=hash_password("x"), role="researcher")
    rev = User(user_id=uuid.uuid4(), email=f"s6d2-rev-{uuid.uuid4().hex[:6]}@u.pk", password_hash=hash_password("x"), role="reviewer")
    db_session.add_all([sub, rev])
    db_session.flush()

    now_ts = datetime.now(timezone.utc)
    tag = uuid.uuid4().hex[:6]
    inst = Institution(
        record_id=uuid.uuid4(), canonical_name=f"Sch Uni {tag}", official_name_as_published=f"Sch Uni {tag}",
        slug=f"sch-uni-{tag}", sector="public", institution_type="university",
        province_territory="ICT", operational_status="active", verification_status="official_listed",
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    db_session.add(inst)
    db_session.flush()

    s_true = Scholarship(
        scholarship_id=uuid.uuid4(), institution_id=inst.record_id, name=f"Ongoing {tag}",
        scholarship_type="merit", is_ongoing=True, source_url="https://u.pk/1", retrieved_at=now_ts,
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    s_false = Scholarship(
        scholarship_id=uuid.uuid4(), institution_id=inst.record_id, name=f"Closed {tag}",
        scholarship_type="other", is_ongoing=False, source_url="https://u.pk/2", retrieved_at=now_ts,
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    s_null = Scholarship(
        scholarship_id=uuid.uuid4(), institution_id=inst.record_id, name=f"Unknown {tag}",
        scholarship_type="need_based", is_ongoing=None, source_url="https://u.pk/3", retrieved_at=now_ts,
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    db_session.add_all([s_true, s_false, s_null])
    db_session.commit()

    r = client.get("/api/v1/public/scholarships", params={"institution_id": str(inst.record_id)})
    assert r.status_code == 200
    items = {it["name"]: it for it in r.json()["items"]}
    assert items[f"Ongoing {tag}"]["is_ongoing"] is True
    assert items[f"Ongoing {tag}"]["availability_status"] == "ongoing"
    assert items[f"Closed {tag}"]["is_ongoing"] is False
    assert items[f"Closed {tag}"]["availability_status"] == "closed_or_one_time"
    assert items[f"Unknown {tag}"]["is_ongoing"] is None
    assert items[f"Unknown {tag}"]["availability_status"] == "unknown"
    assert items[f"Unknown {tag}"]["requires_portal_deadline_verification"] is True
    cav_codes = {c["code"] for c in items[f"Unknown {tag}"]["caveats"]}
    assert "VERIFY_SCHOLARSHIP_DEADLINE" in cav_codes
    assert "SCHOLARSHIP_AVAILABILITY_UNKNOWN" in cav_codes


def test_scholarship_migration_0003_downgrade_and_upgrade():
    cfg = get_alembic_config()
    command.downgrade(cfg, "0002_stage6c_public_views")
    command.upgrade(cfg, "head")


def test_synthetic_226_scholarships_etl_unknown_status_and_idempotency(tmp_path, db_session):
    d = str(tmp_path)
    tag = uuid.uuid4().hex[:6]
    inst_id = str(uuid.uuid4())
    now_iso = "2026-12-02T12:00:00Z"

    with open(os.path.join(d, "institutions.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[
            "record_id", "directory_index", "canonical_name", "official_name_as_published",
            "short_name", "slug", "sector", "institution_type", "province_territory", "city",
            "chartered_by", "operational_status", "verification_status", "official_website_url",
            "detail_source_url", "retrieved_at",
        ])
        w.writeheader()
        w.writerow({
            "record_id": inst_id, "directory_index": "1", "canonical_name": f"Syn226 {tag}",
            "official_name_as_published": f"Syn226 {tag}", "short_name": "S226", "slug": f"syn226-{tag}",
            "sector": "public", "institution_type": "university", "province_territory": "ICT",
            "city": "Islamabad", "chartered_by": "Federal", "operational_status": "active",
            "verification_status": "official_listed", "official_website_url": "https://s226.pk",
            "detail_source_url": "https://hec.gov.pk/s226", "retrieved_at": now_iso,
        })

    sch_rows = []
    for i in range(226):
        sch_rows.append({
            "scholarship_id": str(uuid.uuid4()),
            "institution_id": inst_id,
            "name": f"Scholarship {i} {tag}",
            "scholarship_type": "merit" if i % 2 == 0 else "need_based",
            "description": "Fall 2026 deadline mentioned in text" if i < 3 else "Tuition waiver",
            "coverage_description": "50% fee",
            "source_url": f"https://s226.pk/sch/{i}",
            "retrieved_at": now_iso,
        })
    with open(os.path.join(d, "scholarships.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sch_rows[0].keys()))
        w.writeheader()
        w.writerows(sch_rows)

    importer = ControlledETLImporter(db_session)
    rep1 = importer.run(d, dry_run=False)
    assert rep1.tables["scholarships"].inserted == 226
    assert rep1.tables["scholarships"].status == "PASS"

    # Repeat import idempotent
    rep2 = importer.run(d, dry_run=False)
    assert rep2.tables["scholarships"].inserted == 0
    assert rep2.tables["scholarships"].updated == 0
    assert rep2.tables["scholarships"].unchanged == 226

    # All 226 rows have is_ongoing=None and publication_state='draft'
    rows = db_session.scalars(select(Scholarship).where(Scholarship.institution_id == uuid.UUID(inst_id))).all()
    assert len(rows) == 226
    assert all(r.is_ongoing is None for r in rows)
    assert all(r.publication_state == "draft" for r in rows)
