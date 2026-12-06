"""Controlled ETL Importer tests using a small synthetic dataset (never real Stage 5 CSVs)."""

import csv
import os
import uuid

from sqlalchemy import select

from app.etl.stage6c_importer import ControlledETLImporter
from app.models.governance import ChangeLog
from app.models.institutions import Institution


def _write_csv(directory: str, filename: str, rows: list[dict]):
    path = os.path.join(directory, filename)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def test_controlled_etl_dry_run_idempotency_and_change_detection(tmp_path, db_session):
    d = str(tmp_path)
    tag = uuid.uuid4().hex[:6]
    inst_id = str(uuid.uuid4())
    prog_id = str(uuid.uuid4())
    off_id = str(uuid.uuid4())
    fee_id = str(uuid.uuid4())

    inst_rows = [{
        "record_id": inst_id,
        "directory_index": "999",
        "canonical_name": f"Synthetic Uni {tag}",
        "official_name_as_published": f"Synthetic Uni {tag}",
        "short_name": f"SU-{tag}",
        "slug": f"synthetic-uni-{tag}",
        "sector": "public",
        "institution_type": "university",
        "province_territory": "ICT",
        "city": "Islamabad",
        "chartered_by": "Federal",
        "operational_status": "active",
        "verification_status": "official_listed",
        "official_website_url": "https://syn.edu.pk",
        "detail_source_url": "https://hec.gov.pk/syn",
        "retrieved_at": "2026-12-02T10:00:00Z",
    }]
    prog_rows = [{
        "program_id": prog_id,
        "institution_id": inst_id,
        "department_key": "cs",
        "official_title": "BS Computer Science",
        "normalized_title": "bs computer science",
        "award_title": "BS",
        "discipline_broad": "Computing",
        "discipline_specific": "cs",
        "level": "undergraduate",
        "mode": "on_campus",
        "official_program_url": "https://syn.edu.pk/cs",
        "verification_status": "official_listed",
        "retrieved_at": "2026-12-02T10:00:00Z",
    }]
    off_rows = [{
        "offering_id": off_id,
        "program_id": prog_id,
        "campus_id": "",  # Unresolved campus relationship
        "institution_id": inst_id,
        "raw_campus_name": "Remote Annex",
        "campus_resolution_status": "unresolved_campus",
        "mode": "on_campus",
        "study_shift": "Morning",
        "official_url": "https://syn.edu.pk/cs",
        "verification_status": "official_listed",
        "retrieved_at": "2026-12-02T10:00:00Z",
    }]
    fee_rows = [{
        "schedule_id": fee_id,
        "institution_id": inst_id,
        "offering_id": off_id,
        "academic_session": "2026-2027",
        "currency": "PKR",
        "billing_basis": "per_semester",
        "source_url": "https://syn.edu.pk/fees",
        "verification_status": "official_listed",
        "retrieved_at": "2026-12-02T10:00:00Z",
    }]

    _write_csv(d, "institutions.csv", inst_rows)
    _write_csv(d, "programs.csv", prog_rows)
    _write_csv(d, "program_offerings.csv", off_rows)
    _write_csv(d, "fee_schedules.csv", fee_rows)

    importer = ControlledETLImporter(db_session)

    # 1. Dry-run rolls back cleanly
    dry_rep = importer.run(d, dry_run=True)
    assert dry_rep.committed is False
    assert dry_rep.tables["institutions"].inserted == 1
    assert len(dry_rep.unresolved_relationships) == 1
    assert db_session.query(Institution).filter_by(record_id=uuid.UUID(inst_id)).count() == 0

    # 2. Live commit
    live_rep = importer.run(d, dry_run=False)
    assert live_rep.committed is True
    assert live_rep.reconciliation_passed is True
    assert live_rep.tables["institutions"].inserted == 1

    # 3. Repeat import is idempotent (0 inserted, 0 updated, 1 unchanged)
    rep2 = importer.run(d, dry_run=False)
    assert rep2.tables["institutions"].inserted == 0
    assert rep2.tables["institutions"].updated == 0
    assert rep2.tables["institutions"].unchanged == 1

    # 4. Change-aware upsert logs diff to change_log (no silent overwrite)
    inst_rows[0]["city"] = "Rawalpindi"
    _write_csv(d, "institutions.csv", inst_rows)
    rep3 = importer.run(d, dry_run=False)
    assert rep3.tables["institutions"].updated == 1
    assert rep3.change_log_entries_written >= 1

    cl = db_session.scalars(
        select(ChangeLog).where(ChangeLog.entity_id == uuid.UUID(inst_id), ChangeLog.field_name == "city")
    ).all()
    assert len(cl) == 1
    assert cl[0].old_value == "Islamabad"
    assert cl[0].new_value == "Rawalpindi"
