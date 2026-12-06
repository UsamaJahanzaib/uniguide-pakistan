"""Controlled, Change-Aware, Auditable 17-Table ETL Importer for Stage 5 Staging CSVs.
Supports:
- All 17 Stage 5 tables in strict parent-child dependency order
- dry_run=True (full validation + SQL execution followed by transactional ROLLBACK)
- change-aware upserts (no silent overwrites; logs every field diff to change_log)
- duplicate PK & conflicting source-row detection
- exact per-table reconciliation (source vs target, missing/unexpected PKs, PASS/FAIL)
- unresolved relationship reporting
"""

from dataclasses import dataclass, field
import csv
from datetime import date, datetime
import json
import os
import re
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.academics import (
    AdmissionCycle,
    EligibilityRule,
    FeeComponent,
    FeeSchedule,
    Program,
    ProgramOffering,
    Scholarship,
)
from app.models.governance import ChangeLog, FactVerification, Source
from app.models.institutions import Campus, Department, Institution
from app.models.regulatory import AccreditationBody, ProgramAccreditation, Qualification, RecognitionRecord


def _parse_session_years(session_str: str | None) -> tuple[int | None, int | None, bool]:
    if not session_str:
        return None, None, False
    yrs = [int(y) for y in re.findall(r"(20\d{2})", session_str)]
    if not yrs:
        return None, None, False
    return min(yrs), max(yrs), True


def _parse_acc_dates(b_from: str | None, b_to: str | None, s_start: str | None, s_end: str | None) -> tuple[date | None, date | None, str]:
    start_str = (s_start or b_from or "").strip()
    end_str = (s_end or b_to or "").strip()
    sy = re.findall(r"(19\d{2}|20\d{2})", start_str)
    ey = re.findall(r"(19\d{2}|20\d{2})", end_str)
    vf = date(int(sy[0]), 1, 1) if sy else None
    vt = date(int(ey[-1]), 12, 31) if ey else None
    prec = "year_end" if vt else ("batch_bound" if vf else "undated")
    return vf, vt, prec


def _parse_date(val: str | None) -> date | None:
    if not val:
        return None
    return date.fromisoformat(val.strip()[:10])


def _parse_dt(val: str | None) -> datetime | None:
    if not val:
        return None
    return datetime.fromisoformat(val.strip().replace("Z", "+00:00"))


def _read_csv(directory: str, filename: str) -> list[dict[str, str]]:
    path = os.path.join(directory, filename)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


@dataclass
class TableReconciliation:
    table: str
    source_rows: int = 0
    unique_source_pks: int = 0
    duplicate_source_pks: int = 0
    inserted: int = 0
    updated: int = 0
    unchanged: int = 0
    rejected: int = 0
    unresolved: int = 0
    target_rows: int = 0
    missing_source_pks: int = 0
    unexpected_target_pks: int = 0
    fk_integrity_ok: bool = True
    status: str = "PASS"


@dataclass
class ImportReport:
    dry_run: bool
    committed: bool
    tables: dict[str, TableReconciliation] = field(default_factory=dict)
    change_log_entries_written: int = 0
    unresolved_relationships: list[dict[str, str]] = field(default_factory=list)
    conflicts: list[dict[str, str]] = field(default_factory=list)
    reconciliation_passed: bool = True


class ControlledETLImporter:
    def __init__(self, db: Session, actor_id: uuid.UUID | None = None):
        self.db = db
        self.actor_label = str(actor_id) if actor_id else "stage6c_importer"

    def _upsert_row(
        self,
        *,
        model,
        pk_attr: str,
        pk_val: uuid.UUID,
        values: dict,
        entity_type: str,
        stats: TableReconciliation,
        report: ImportReport,
        seen_pks: set[uuid.UUID],
        generated_cl_ids: set[uuid.UUID],
    ) -> None:
        if pk_val in seen_pks:
            stats.duplicate_source_pks += 1
            stats.rejected += 1
            report.conflicts.append({
                "table": stats.table,
                "pk": str(pk_val),
                "issue": "Duplicate/conflicting primary key in source CSV",
            })
            return
        seen_pks.add(pk_val)

        existing = self.db.scalar(select(model).where(getattr(model, pk_attr) == pk_val))
        if existing is None:
            self.db.add(model(**{pk_attr: pk_val, **values}))
            stats.inserted += 1
            return

        changed_fields = []
        for k, new_v in values.items():
            old_v = getattr(existing, k)
            if old_v != new_v:
                changed_fields.append((k, old_v, new_v))
                setattr(existing, k, new_v)

        if changed_fields:
            stats.updated += 1
            for field_name, old_v, new_v in changed_fields:
                cl_id = uuid.uuid4()
                generated_cl_ids.add(cl_id)
                self.db.add(
                    ChangeLog(
                        change_id=cl_id,
                        entity_type=entity_type,
                        entity_id=pk_val,
                        field_name=field_name,
                        old_value=None if old_v is None else str(old_v),
                        new_value=None if new_v is None else str(new_v),
                        changed_by=self.actor_label,
                        reason="Stage 6C.1 change-aware upsert",
                    )
                )
                report.change_log_entries_written += 1
        else:
            stats.unchanged += 1

    def _finalize_recon(
        self,
        *,
        model,
        pk_attr: str,
        stats: TableReconciliation,
        seen_pks: set[uuid.UUID],
        strict_scope: bool,
        ignored_target_pks: set[uuid.UUID] | None = None,
    ) -> None:
        stats.unique_source_pks = len(seen_pks)
        target_pks = set(self.db.scalars(select(getattr(model, pk_attr))).all())
        stats.target_rows = len(target_pks)
        stats.missing_source_pks = len(seen_pks - target_pks)
        extra = target_pks - seen_pks - (ignored_target_pks or set())
        stats.unexpected_target_pks = len(extra) if strict_scope else 0
        ok = (
            stats.duplicate_source_pks == 0
            and stats.rejected == 0
            and stats.missing_source_pks == 0
            and stats.fk_integrity_ok
            and (stats.unexpected_target_pks == 0 if strict_scope else True)
        )
        stats.status = "PASS" if ok else "FAIL"

    def run(
        self,
        data_dir: str,
        *,
        dry_run: bool = True,
        default_pub_state: str = "draft",
        strict_scope: bool = False,
    ) -> ImportReport:
        report = ImportReport(dry_run=dry_run, committed=False)
        generated_cl_ids: set[uuid.UUID] = set()

        def process_table(filename: str, table_name: str, model, pk_attr: str, entity_type: str, row_mapper, ignore_pks: set[uuid.UUID] | None = None):
            rows = _read_csv(data_dir, filename)
            st = TableReconciliation(table=table_name, source_rows=len(rows))
            seen: set[uuid.UUID] = set()
            for r in rows:
                pk_val, vals, unres_msg = row_mapper(r)
                if unres_msg:
                    st.unresolved += 1
                    report.unresolved_relationships.append({"entity_type": entity_type, "entity_id": str(pk_val), "issue": unres_msg})
                self._upsert_row(
                    model=model, pk_attr=pk_attr, pk_val=pk_val, values=vals,
                    entity_type=entity_type, stats=st, report=report,
                    seen_pks=seen, generated_cl_ids=generated_cl_ids,
                )
            self.db.flush()
            self._finalize_recon(
                model=model, pk_attr=pk_attr, stats=st, seen_pks=seen,
                strict_scope=strict_scope, ignored_target_pks=ignore_pks,
            )
            if st.status != "PASS":
                report.reconciliation_passed = False
            report.tables[table_name] = st

        try:
            # 1. sources
            process_table("sources.csv", "sources", Source, "source_id", "source", lambda r: (
                uuid.UUID(r["source_id"]),
                {"authority_name": r["authority_name"], "source_url": r["source_url"], "stage_origin": r["stage_origin"]},
                None,
            ))

            # 2. accreditation_bodies
            process_table("accreditation_bodies.csv", "accreditation_bodies", AccreditationBody, "record_id", "accreditation_body", lambda r: (
                uuid.UUID(r["record_id"]),
                {
                    "authority_code": r["authority_code"], "name": r["name"], "acronym": r["acronym"],
                    "official_website_url": r.get("official_website_url") or None,
                    "directory_url": r.get("directory_url") or None,
                },
                None,
            ))

            # 3. institutions
            process_table("institutions.csv", "institutions", Institution, "record_id", "institution", lambda r: (
                uuid.UUID(r["record_id"]),
                {
                    "directory_index": int(r["directory_index"]) if r.get("directory_index") else None,
                    "canonical_name": r["canonical_name"], "official_name_as_published": r["official_name_as_published"],
                    "short_name": r.get("short_name") or None, "slug": r["slug"], "sector": r["sector"],
                    "institution_type": r["institution_type"], "province_territory": r["province_territory"],
                    "city": r.get("city") or None, "chartered_by": r.get("chartered_by") or None,
                    "operational_status": r["operational_status"], "verification_status": r["verification_status"],
                    "official_website_url": r.get("official_website_url") or None,
                    "detail_source_url": r.get("detail_source_url") or None,
                    "retrieved_at": _parse_dt(r.get("retrieved_at")), "publication_state": default_pub_state,
                },
                None,
            ))

            # 4. campuses
            process_table("campuses.csv", "campuses", Campus, "record_id", "campus", lambda r: (
                uuid.UUID(r["record_id"]),
                {
                    "parent_institution_id": uuid.UUID(r["parent_institution_id"]),
                    "official_name": r["official_name"], "normalized_name": r["normalized_name"],
                    "campus_type": r["campus_type"], "campus_record_origin": r["campus_record_origin"],
                    "province_territory": r["province_territory"], "city": r.get("city") or None,
                    "hec_recognition_status": r["hec_recognition_status"], "operational_status": r["operational_status"],
                    "is_main_campus": r.get("is_main_campus") in ("1", "true", "True"),
                    "publication_state": default_pub_state,
                },
                None,
            ))

            # 5. departments
            process_table("departments.csv", "departments", Department, "department_id", "department", lambda r: (
                uuid.UUID(r["department_id"]),
                {
                    "institution_id": uuid.UUID(r["institution_id"]),
                    "department_name": r["department_name"],
                    "normalized_name": r["normalized_name"],
                    "faculty_or_school": r.get("faculty_or_school") or None,
                },
                None,
            ))

            # 6. programs
            process_table("programs.csv", "programs", Program, "program_id", "program", lambda r: (
                uuid.UUID(r["program_id"]),
                {
                    "institution_id": uuid.UUID(r["institution_id"]),
                    "department_id": uuid.UUID(r["department_id"]) if r.get("department_id") else None,
                    "department_key": r.get("department_key") or None,
                    "official_title": r["official_title"], "normalized_title": r["normalized_title"],
                    "award_title": r.get("award_title") or None, "discipline_broad": r.get("discipline_broad") or None,
                    "discipline_specific": r.get("discipline_specific") or None,
                    "level": r["level"], "mode": r["mode"],
                    "duration_years": float(r["duration_years"]) if r.get("duration_years") else None,
                    "credit_hours": float(r["credit_hours"]) if r.get("credit_hours") else None,
                    "official_program_url": r.get("official_program_url") or None,
                    "verification_status": r["verification_status"],
                    "retrieved_at": _parse_dt(r.get("retrieved_at")), "publication_state": default_pub_state,
                },
                None,
            ))

            # 7. program_offerings
            process_table("program_offerings.csv", "program_offerings", ProgramOffering, "offering_id", "program_offering", lambda r: (
                uuid.UUID(r["offering_id"]),
                {
                    "program_id": uuid.UUID(r["program_id"]),
                    "campus_id": uuid.UUID(r["campus_id"]) if r.get("campus_id") else None,
                    "institution_id": uuid.UUID(r["institution_id"]),
                    "raw_campus_name": r.get("raw_campus_name") or None,
                    "campus_resolution_status": r["campus_resolution_status"],
                    "mode": r["mode"], "study_shift": r.get("study_shift") or None,
                    "catalog_status": r.get("catalog_status") or None,
                    "official_url": r.get("official_url") or None,
                    "verification_status": r["verification_status"],
                    "retrieved_at": _parse_dt(r.get("retrieved_at")), "publication_state": default_pub_state,
                },
                f"campus_id IS NULL ({r.get('campus_resolution_status')}: '{r.get('raw_campus_name')}')" if not r.get("campus_id") else None,
            ))

            # 8. eligibility_rules
            process_table("eligibility_rules.csv", "eligibility_rules", EligibilityRule, "rule_id", "eligibility_rule", lambda r: (
                uuid.UUID(r["rule_id"]),
                {
                    "institution_id": uuid.UUID(r["institution_id"]),
                    "offering_id": uuid.UUID(r["offering_id"]) if r.get("offering_id") else None,
                    "scope_type": r["scope_type"], "academic_session": r.get("academic_session") or None,
                    "applicant_qualification": r.get("applicant_qualification") or None,
                    "minimum_marks_percent": float(r["minimum_marks_percent"]) if r.get("minimum_marks_percent") else None,
                    "minimum_grade": r.get("minimum_grade") or None,
                    "entry_test_name": r.get("entry_test_name") or None,
                    "entry_test_minimum": float(r["entry_test_minimum"]) if r.get("entry_test_minimum") else None,
                    "entry_test_weight_percent": float(r["entry_test_weight_percent"]) if r.get("entry_test_weight_percent") else None,
                    "official_wording": r.get("official_wording") or None,
                    "structured_criteria": json.loads(r["structured_criteria"]) if r.get("structured_criteria") else None,
                    "source_url": r["source_url"], "verification_status": r["verification_status"],
                    "retrieved_at": _parse_dt(r.get("retrieved_at")), "publication_state": default_pub_state,
                },
                None,
            ))

            # 9. admission_cycles
            process_table("admission_cycles.csv", "admission_cycles", AdmissionCycle, "cycle_id", "admission_cycle", lambda r: (
                uuid.UUID(r["cycle_id"]),
                {
                    "institution_id": uuid.UUID(r["institution_id"]),
                    "offering_id": uuid.UUID(r["offering_id"]) if r.get("offering_id") else None,
                    "academic_session": r.get("academic_session") or None,
                    "cycle_name": r["cycle_name"], "intake_name": r.get("intake_name") or None,
                    "application_open_date": _parse_date(r.get("application_open_date")),
                    "application_deadline_date": _parse_date(r.get("application_deadline_date")),
                    "test_date": _parse_date(r.get("test_date")),
                    "admission_status": r["admission_status"], "source_url": r.get("source_url") or None,
                    "retrieved_at": _parse_dt(r.get("retrieved_at")), "publication_state": default_pub_state,
                },
                None,
            ))

            # 10. fee_schedules
            def _map_fee(r):
                sy, ey, is_dated = _parse_session_years(r.get("academic_session"))
                return (
                    uuid.UUID(r["schedule_id"]),
                    {
                        "institution_id": uuid.UUID(r["institution_id"]),
                        "offering_id": uuid.UUID(r["offering_id"]) if r.get("offering_id") else None,
                        "academic_session": r.get("academic_session") or None,
                        "session_start_year": sy, "session_end_year": ey, "is_session_dated": is_dated,
                        "applicant_category": r.get("applicant_category") or None,
                        "currency": r["currency"], "billing_basis": r["billing_basis"],
                        "source_url": r.get("source_url") or None, "verification_status": r["verification_status"],
                        "retrieved_at": _parse_dt(r.get("retrieved_at")), "publication_state": default_pub_state,
                    },
                    None,
                )
            process_table("fee_schedules.csv", "fee_schedules", FeeSchedule, "schedule_id", "fee_schedule", _map_fee)

            # 11. fee_components
            process_table("fee_components.csv", "fee_components", FeeComponent, "component_id", "fee_component", lambda r: (
                uuid.UUID(r["component_id"]),
                {
                    "schedule_id": uuid.UUID(r["schedule_id"]),
                    "component_type": r["component_type"],
                    "amount": float(r["amount"]),
                    "currency": r["currency"],
                    "is_refundable": r.get("is_refundable") in ("1", "true", "True"),
                },
                None,
            ))

            # 12. scholarships
            process_table("scholarships.csv", "scholarships", Scholarship, "scholarship_id", "scholarship", lambda r: (
                uuid.UUID(r["scholarship_id"]),
                {
                    "institution_id": uuid.UUID(r["institution_id"]),
                    "name": r["name"], "scholarship_type": r["scholarship_type"],
                    "description": r.get("description") or None,
                    "coverage_description": r.get("coverage_description") or None,
                    "is_ongoing": None,
                    "source_url": r.get("source_url") or None,
                    "retrieved_at": _parse_dt(r.get("retrieved_at")), "publication_state": default_pub_state,
                },
                None,
            ))

            # 13. program_accreditations
            def _map_acc(r):
                vf, vt, prec = _parse_acc_dates(r.get("batch_from"), r.get("batch_to"), r.get("session_start"), r.get("session_end"))
                unres = "matched_institution_id IS NULL (unmatched college/institute)" if not r.get("matched_institution_id") else None
                return (
                    uuid.UUID(r["record_id"]),
                    {
                        "accreditation_body_id": uuid.UUID(r["accreditation_body_id"]),
                        "authority_acronym": r["authority_acronym"],
                        "raw_institution_name": r.get("raw_institution_name") or None,
                        "matched_institution_id": uuid.UUID(r["matched_institution_id"]) if r.get("matched_institution_id") else None,
                        "matched_campus_id": uuid.UUID(r["matched_campus_id"]) if r.get("matched_campus_id") else None,
                        "program_title": r.get("program_title") or None,
                        "qualification_level": r.get("qualification_level") or None,
                        "status_normalized": r["status_normalized"],
                        "status_as_published": r.get("status_as_published") or None,
                        "valid_from_date": vf, "valid_to_date": vt, "validity_precision": prec,
                        "batch_from": r.get("batch_from") or None, "batch_to": r.get("batch_to") or None,
                        "session_start": r.get("session_start") or None, "session_end": r.get("session_end") or None,
                        "source_url": r.get("source_url") or None, "verification_status": r["verification_status"],
                        "retrieved_at": _parse_dt(r.get("retrieved_at")), "publication_state": default_pub_state,
                    },
                    unres,
                )
            process_table("program_accreditations.csv", "program_accreditations", ProgramAccreditation, "record_id", "program_accreditation", _map_acc)

            # 14. qualifications
            process_table("qualifications.csv", "qualifications", Qualification, "record_id", "qualification", lambda r: (
                uuid.UUID(r["record_id"]),
                {
                    "sr_no": r.get("sr_no") or None,
                    "university_or_campus_raw": r["university_or_campus_raw"],
                    "matched_institution_id": uuid.UUID(r["matched_institution_id"]) if r.get("matched_institution_id") else None,
                    "matched_campus_id": uuid.UUID(r["matched_campus_id"]) if r.get("matched_campus_id") else None,
                    "qualification_level": r.get("qualification_level") or None,
                    "qualification_scope": "hec_level_7_8_noc",
                    "program_title": r.get("program_title") or None,
                    "noc_status": r.get("noc_status") or None,
                    "with_effect_from": r.get("with_effect_from") or None,
                    "date_of_issue": r.get("date_of_issue") or None,
                    "source_url": r.get("source_url") or None,
                    "verification_status": r["verification_status"],
                    "retrieved_at": _parse_dt(r.get("retrieved_at")), "publication_state": default_pub_state,
                },
                "matched_institution_id IS NULL" if not r.get("matched_institution_id") else None,
            ))

            # 15. recognition_records
            process_table("recognition_records.csv", "recognition_records", RecognitionRecord, "recognition_id", "recognition_record", lambda r: (
                uuid.UUID(r["recognition_id"]),
                {
                    "entity_type": r["entity_type"],
                    "institution_id": uuid.UUID(r["institution_id"]),
                    "campus_id": uuid.UUID(r["campus_id"]) if r.get("campus_id") else None,
                    "recognition_authority": r["recognition_authority"],
                    "recognition_type": r["recognition_type"],
                    "recognition_status": r["recognition_status"],
                    "entity_classification": r["entity_classification"],
                    "operational_status": r["operational_status"],
                    "verification_status": r["verification_status"],
                    "record_origin": r["record_origin"],
                    "valid_from": _parse_date(r.get("valid_from")),
                    "valid_to": _parse_date(r.get("valid_to")),
                    "source_url": r.get("source_url") or None,
                    "retrieved_at": _parse_dt(r.get("retrieved_at")),
                },
                None,
            ))

            # 16. fact_verifications
            process_table("fact_verifications.csv", "fact_verifications", FactVerification, "verification_id", "fact_verification", lambda r: (
                uuid.UUID(r["verification_id"]),
                {
                    "entity_type": r["entity_type"],
                    "entity_id": uuid.UUID(r["entity_id"]),
                    "verification_status": r["verification_status"],
                    "source_id": uuid.UUID(r["source_id"]) if r.get("source_id") else None,
                    "verified_at": _parse_dt(r.get("verified_at")),
                    "notes": r.get("notes") or None,
                },
                None,
            ))

            # 17. change_log
            process_table("change_log.csv", "change_log", ChangeLog, "change_id", "change_log", lambda r: (
                uuid.UUID(r["change_id"]),
                {
                    "entity_type": r["entity_type"],
                    "entity_id": uuid.UUID(r["entity_id"]),
                    "field_name": r["field_name"],
                    "old_value": r.get("old_value") or None,
                    "new_value": r.get("new_value") or None,
                    "changed_by": r["changed_by"],
                    "changed_at": _parse_dt(r.get("changed_at")),
                    "reason": r.get("reason") or None,
                },
                None,
            ), ignore_pks=generated_cl_ids)

            if dry_run:
                self.db.rollback()
                report.committed = False
            else:
                self.db.commit()
                report.committed = True

        except Exception:
            self.db.rollback()
            raise

        return report
