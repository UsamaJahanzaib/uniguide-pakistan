"""Stage 6C.1 Full 17-Table Synthetic ETL, Exact Reconciliation, Conflict Detection, and Rollback Tests."""

import csv
from datetime import date, timedelta
import os
import uuid

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.etl.stage6c_importer import ControlledETLImporter
from app.models.governance import ChangeLog
from app.models.institutions import Institution


def _write_csv(directory: str, filename: str, rows: list[dict]):
    with open(os.path.join(directory, filename), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def _build_synthetic_17_tables(d: str, tag: str) -> dict[str, str]:
    now_iso = "2026-12-02T12:00:00Z"
    today = date.today()
    src_id = str(uuid.uuid4())
    body_id = str(uuid.uuid4())
    inst1, inst2 = str(uuid.uuid4()), str(uuid.uuid4())
    camp1, camp2 = str(uuid.uuid4()), str(uuid.uuid4())
    dept1 = str(uuid.uuid4())
    prog1, prog2 = str(uuid.uuid4()), str(uuid.uuid4())
    off1, off2, off3 = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
    elig1 = str(uuid.uuid4())
    adm1, adm2 = str(uuid.uuid4()), str(uuid.uuid4())
    fee1, fee2 = str(uuid.uuid4()), str(uuid.uuid4())
    fc1, fc2 = str(uuid.uuid4()), str(uuid.uuid4())
    sch1 = str(uuid.uuid4())
    acc1, acc2, acc3, acc4 = str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4()), str(uuid.uuid4())
    qual1 = str(uuid.uuid4())
    rec1, rec2 = str(uuid.uuid4()), str(uuid.uuid4())
    fv1 = str(uuid.uuid4())
    cl1 = str(uuid.uuid4())

    _write_csv(d, "sources.csv", [{"source_id": src_id, "authority_name": "HEC", "source_url": f"https://hec.gov.pk/{tag}", "stage_origin": "stage1"}])
    _write_csv(d, "accreditation_bodies.csv", [{"record_id": body_id, "authority_code": f"PEC-{tag}", "name": "PEC", "acronym": "PEC", "official_website_url": "https://pec.org.pk", "directory_url": "https://pec.org.pk/dir"}])
    _write_csv(d, "institutions.csv", [
        {"record_id": inst1, "directory_index": "1", "canonical_name": f"Syn Uni A {tag}", "official_name_as_published": f"Syn Uni A {tag}", "short_name": f"SUA-{tag}", "slug": f"syn-a-{tag}", "sector": "public", "institution_type": "university", "province_territory": "ICT", "city": "Islamabad", "chartered_by": "Federal", "operational_status": "active", "verification_status": "official_listed", "official_website_url": "https://sua.edu.pk", "detail_source_url": f"https://hec.gov.pk/{tag}", "retrieved_at": now_iso},
        {"record_id": inst2, "directory_index": "2", "canonical_name": f"Syn Inst B {tag}", "official_name_as_published": f"Syn Inst B {tag}", "short_name": f"SIB-{tag}", "slug": f"syn-b-{tag}", "sector": "private", "institution_type": "classification_pending", "province_territory": "Punjab", "city": "Lahore", "chartered_by": "Punjab", "operational_status": "active", "verification_status": "official_listed", "official_website_url": "https://sib.edu.pk", "detail_source_url": f"https://hec.gov.pk/{tag}-b", "retrieved_at": now_iso},
    ])
    _write_csv(d, "campuses.csv", [
        {"record_id": camp1, "parent_institution_id": inst1, "official_name": f"Syn A Main {tag}", "normalized_name": f"Main {tag}", "campus_type": "main_campus", "campus_record_origin": "documented_stage3_main_campus", "province_territory": "ICT", "city": "Islamabad", "hec_recognition_status": "unverified", "operational_status": "active", "is_main_campus": "1"},
        {"record_id": camp2, "parent_institution_id": inst1, "official_name": f"Syn A Lahore {tag}", "normalized_name": f"Lahore {tag}", "campus_type": "sub_campus", "campus_record_origin": "stage1_hec_directory", "province_territory": "Punjab", "city": "Lahore", "hec_recognition_status": "recognized", "operational_status": "active", "is_main_campus": "0"},
    ])
    _write_csv(d, "departments.csv", [{"department_id": dept1, "institution_id": inst1, "department_name": "Computer Science", "normalized_name": "computer science", "faculty_or_school": "Computing"}])
    _write_csv(d, "programs.csv", [
        {"program_id": prog1, "institution_id": inst1, "department_id": dept1, "department_key": "computer science", "official_title": "BS CS", "normalized_title": "bs cs", "award_title": "BS", "discipline_broad": "Computing", "discipline_specific": "cs", "level": "undergraduate", "mode": "on_campus", "duration_years": "4", "credit_hours": "130", "official_program_url": "https://sua.edu.pk/cs", "verification_status": "official_listed", "retrieved_at": now_iso},
        {"program_id": prog2, "institution_id": inst2, "department_id": "", "department_key": "", "official_title": "BS AI", "normalized_title": "bs ai", "award_title": "BS", "discipline_broad": "Computing", "discipline_specific": "ai", "level": "undergraduate", "mode": "on_campus", "duration_years": "4", "credit_hours": "130", "official_program_url": "https://sib.edu.pk/ai", "verification_status": "official_listed", "retrieved_at": now_iso},
    ])
    _write_csv(d, "program_offerings.csv", [
        {"offering_id": off1, "program_id": prog1, "campus_id": camp1, "institution_id": inst1, "raw_campus_name": f"Main {tag}", "campus_resolution_status": "verified_main_campus", "mode": "on_campus", "study_shift": "Morning", "catalog_status": "active", "official_url": "https://sua.edu.pk/cs", "verification_status": "official_listed", "retrieved_at": now_iso},
        {"offering_id": off2, "program_id": prog1, "campus_id": camp2, "institution_id": inst1, "raw_campus_name": f"Lahore {tag}", "campus_resolution_status": "verified_stage1_sub_campus", "mode": "on_campus", "study_shift": "Morning", "catalog_status": "active", "official_url": "https://sua.edu.pk/cs-lhr", "verification_status": "official_listed", "retrieved_at": now_iso},
        {"offering_id": off3, "program_id": prog2, "campus_id": "", "institution_id": inst2, "raw_campus_name": "Unverified Annex", "campus_resolution_status": "unresolved_campus", "mode": "on_campus", "study_shift": "Morning", "catalog_status": "active", "official_url": "https://sib.edu.pk/ai", "verification_status": "official_listed", "retrieved_at": now_iso},
    ])
    _write_csv(d, "eligibility_rules.csv", [{"rule_id": elig1, "institution_id": inst1, "offering_id": off1, "scope_type": "offering_specific", "academic_session": "2026-2027", "applicant_qualification": "HSSC >= 60%", "minimum_marks_percent": "60.0", "minimum_grade": "", "entry_test_name": "NAT", "entry_test_minimum": "50.0", "entry_test_weight_percent": "50.0", "official_wording": "HSSC >= 60% + NAT >= 50", "structured_criteria": '{"minimum_marks_percent": 60.0}', "source_url": "https://sua.edu.pk/elig", "verification_status": "official_listed", "retrieved_at": now_iso}])
    _write_csv(d, "admission_cycles.csv", [
        {"cycle_id": adm1, "institution_id": inst1, "offering_id": off1, "academic_session": "Spring 2027", "cycle_name": "Spring 2027", "intake_name": "Spring 2027", "application_open_date": str(today - timedelta(days=5)), "application_deadline_date": str(today + timedelta(days=20)), "test_date": str(today + timedelta(days=25)), "admission_status": "open", "source_url": "https://sua.edu.pk/adm", "retrieved_at": now_iso},
        {"cycle_id": adm2, "institution_id": inst1, "offering_id": "", "academic_session": "Fall 2025", "cycle_name": "Fall 2025", "intake_name": "Fall 2025", "application_open_date": "2025-07-01", "application_deadline_date": "2025-08-15", "test_date": "2025-08-25", "admission_status": "closed", "source_url": "https://sua.edu.pk/adm25", "retrieved_at": now_iso},
    ])
    _write_csv(d, "fee_schedules.csv", [
        {"schedule_id": fee1, "institution_id": inst1, "offering_id": off1, "academic_session": "2026-2027", "applicant_category": "Local", "currency": "PKR", "billing_basis": "per_semester", "source_url": "https://sua.edu.pk/fees", "verification_status": "official_listed", "retrieved_at": now_iso},
        {"schedule_id": fee2, "institution_id": inst1, "offering_id": off1, "academic_session": "2023-2024", "applicant_category": "Local", "currency": "PKR", "billing_basis": "per_semester", "source_url": "https://sua.edu.pk/fees23", "verification_status": "official_listed", "retrieved_at": now_iso},
    ])
    _write_csv(d, "fee_components.csv", [
        {"component_id": fc1, "schedule_id": fee1, "component_type": "tuition_per_semester", "amount": "90000", "currency": "PKR", "is_refundable": "0"},
        {"component_id": fc2, "schedule_id": fee2, "component_type": "tuition_per_semester", "amount": "70000", "currency": "PKR", "is_refundable": "0"},
    ])
    _write_csv(d, "scholarships.csv", [{"scholarship_id": sch1, "institution_id": inst1, "name": f"Merit Grant {tag}", "scholarship_type": "merit", "description": "Top 10%", "coverage_description": "50% tuition", "source_url": "https://sua.edu.pk/sch", "retrieved_at": now_iso}])
    _write_csv(d, "program_accreditations.csv", [
        {"record_id": acc1, "accreditation_body_id": body_id, "authority_acronym": "PEC", "raw_institution_name": f"Syn Uni A {tag}", "matched_institution_id": inst1, "matched_campus_id": camp1, "program_title": "BS CS", "qualification_level": "Undergraduate", "status_normalized": "accredited", "status_as_published": "Accredited", "batch_from": "2024", "batch_to": "2027", "session_start": "", "session_end": "", "source_url": "https://pec.org.pk/1", "verification_status": "official_listed", "retrieved_at": now_iso},
        {"record_id": acc2, "accreditation_body_id": body_id, "authority_acronym": "PEC", "raw_institution_name": f"Syn Uni A {tag}", "matched_institution_id": inst1, "matched_campus_id": camp1, "program_title": "BS CS Old", "qualification_level": "Undergraduate", "status_normalized": "accredited", "status_as_published": "Accredited", "batch_from": "2024", "batch_to": "2025", "session_start": "", "session_end": "", "source_url": "https://pec.org.pk/2", "verification_status": "official_listed", "retrieved_at": now_iso},
        {"record_id": acc3, "accreditation_body_id": body_id, "authority_acronym": "PEC", "raw_institution_name": f"Syn Uni A {tag}", "matched_institution_id": inst1, "matched_campus_id": camp1, "program_title": "BS EE Cond", "qualification_level": "Undergraduate", "status_normalized": "conditional_or_provisional", "status_as_published": "Provisional", "batch_from": "", "batch_to": "", "session_start": "", "session_end": "", "source_url": "https://pec.org.pk/3", "verification_status": "official_listed", "retrieved_at": now_iso},
        {"record_id": acc4, "accreditation_body_id": body_id, "authority_acronym": "NAEAC", "raw_institution_name": f"Syn Uni A {tag}", "matched_institution_id": inst1, "matched_campus_id": "", "program_title": "BS Agri NonAcc", "qualification_level": "Undergraduate", "status_normalized": "not_accredited", "status_as_published": "Not Accredited", "batch_from": "", "batch_to": "", "session_start": "", "session_end": "", "source_url": "https://naeac.org.pk/4", "verification_status": "official_listed", "retrieved_at": now_iso},
    ])
    _write_csv(d, "qualifications.csv", [{"record_id": qual1, "sr_no": "1", "university_or_campus_raw": f"Syn Uni A {tag}", "matched_institution_id": inst1, "matched_campus_id": camp1, "qualification_level": "Level 7", "program_title": "MS CS", "noc_status": "NOC Issued", "with_effect_from": "2024", "date_of_issue": "2024-01-15", "source_url": "https://hec.gov.pk/noc", "verification_status": "official_listed", "retrieved_at": now_iso}])
    _write_csv(d, "recognition_records.csv", [
        {"recognition_id": rec1, "entity_type": "institution", "institution_id": inst1, "campus_id": "", "recognition_authority": "HEC", "recognition_type": "hec_chartered_hei_directory", "recognition_status": "recognized", "entity_classification": "university", "operational_status": "active", "verification_status": "official_listed", "record_origin": "sourced_stage1_hec_directory", "valid_from": "", "valid_to": "", "source_url": f"https://hec.gov.pk/{tag}", "retrieved_at": now_iso},
        {"recognition_id": rec2, "entity_type": "campus", "institution_id": inst1, "campus_id": camp2, "recognition_authority": "HEC", "recognition_type": "hec_campuses_directory_sub_campus", "recognition_status": "recognized", "entity_classification": "sub_campus", "operational_status": "active", "verification_status": "official_listed", "record_origin": "sourced_stage1_hec_directory", "valid_from": "", "valid_to": "", "source_url": "https://hec.gov.pk/camp", "retrieved_at": now_iso},
    ])
    _write_csv(d, "fact_verifications.csv", [{"verification_id": fv1, "entity_type": "institution", "entity_id": inst1, "verification_status": "official_listed", "source_id": src_id, "verified_at": now_iso, "notes": "Verified"}])
    _write_csv(d, "change_log.csv", [{"change_id": cl1, "entity_type": "institution", "entity_id": inst1, "field_name": "seed", "old_value": "", "new_value": "init", "changed_by": "synthetic_seed", "changed_at": now_iso, "reason": "Baseline seed"}])
    return {"inst1": inst1, "inst2": inst2, "camp1": camp1, "off3": off3}


def test_full_17_table_etl_reconciliation_conflicts_and_rollback(tmp_path, db_session):
    d = str(tmp_path)
    tag = uuid.uuid4().hex[:6]
    ids = _build_synthetic_17_tables(d, tag)
    importer = ControlledETLImporter(db_session)

    # 1. Dry-run leaves DB unchanged
    dry_rep = importer.run(d, dry_run=True)
    assert len(dry_rep.tables) == 17
    assert dry_rep.committed is False
    assert dry_rep.reconciliation_passed is True
    assert db_session.query(Institution).filter_by(record_id=uuid.UUID(ids["inst1"])).count() == 0

    # 2. Full 17-table live import + exact reconciliation
    live_rep = importer.run(d, dry_run=False)
    assert live_rep.committed is True
    assert live_rep.reconciliation_passed is True
    assert len(live_rep.tables) == 17
    for tname, st in live_rep.tables.items():
        assert st.status == "PASS", f"{tname} failed reconciliation"
        assert st.missing_source_pks == 0
        assert st.duplicate_source_pks == 0
        assert st.inserted == st.source_rows
    assert any(u["entity_id"] == ids["off3"] for u in live_rep.unresolved_relationships)

    # 3. Repeat import is strictly idempotent (0 inserted, 0 updated, 0 change_log rows written)
    rep_repeat = importer.run(d, dry_run=False)
    assert rep_repeat.change_log_entries_written == 0
    for st in rep_repeat.tables.values():
        assert st.inserted == 0
        assert st.updated == 0
        assert st.unchanged == st.source_rows

    # 4. Changed-record import writes change_log without silent overwrite
    inst_path = os.path.join(d, "institutions.csv")
    with open(inst_path, encoding="utf-8") as f:
        inst_rows = list(csv.DictReader(f))
    inst_rows[0]["city"] = "Quetta"
    _write_csv(d, "institutions.csv", inst_rows)

    rep_upd = importer.run(d, dry_run=False)
    assert rep_upd.tables["institutions"].updated == 1
    assert rep_upd.change_log_entries_written == 1
    cl_rows = db_session.scalars(select(ChangeLog).where(ChangeLog.entity_id == uuid.UUID(ids["inst1"]), ChangeLog.field_name == "city")).all()
    assert len(cl_rows) == 1
    assert cl_rows[0].old_value == "Islamabad"
    assert cl_rows[0].new_value == "Quetta"

    # 5. Conflicting duplicate PK in CSV is detected and flagged FAIL (no silent overwrite)
    inst_rows.append(dict(inst_rows[0], city="Karachi"))
    _write_csv(d, "institutions.csv", inst_rows)
    rep_dup = importer.run(d, dry_run=True)
    assert rep_dup.tables["institutions"].duplicate_source_pks == 1
    assert rep_dup.tables["institutions"].rejected == 1
    assert rep_dup.tables["institutions"].status == "FAIL"
    assert rep_dup.reconciliation_passed is False

    # 6. Forced child FK failure rolls back parent institution changes in same transaction
    inst_rows.pop()
    inst_rows[0]["city"] = "ShouldRollBack"
    _write_csv(d, "institutions.csv", inst_rows)
    camp_path = os.path.join(d, "campuses.csv")
    with open(camp_path, encoding="utf-8") as f:
        camp_rows = list(csv.DictReader(f))
    camp_rows.append(dict(camp_rows[0], record_id=str(uuid.uuid4()), parent_institution_id=str(uuid.uuid4()), normalized_name="Orphan"))
    _write_csv(d, "campuses.csv", camp_rows)

    with pytest.raises(IntegrityError):
        importer.run(d, dry_run=False)
    assert db_session.scalar(select(Institution.city).where(Institution.record_id == uuid.UUID(ids["inst1"]))) == "Quetta"
