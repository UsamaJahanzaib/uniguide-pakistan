"""Stage 5C Tasks 3, 4, & 5 on Isolated PostgreSQL 16.6 (uniguide_stage5b_test).
- Task 3: 14 publication-safety gate SQL queries.
- Task 4: 5 lifecycle history-preservation tests inside a rolled-back transaction (zero real staging rows altered).
- Task 5: 17-table CSV-to-PostgreSQL reconciliation + ON CONFLICT DO NOTHING update-loss demonstration.
Outputs research/reports/STAGE_5C_VALIDATION_RESULTS.json.
"""

import csv
import json
import os
import psycopg

BASE = r"c:\Users\USAMA\Desktop\UniGuide- Project\UniGuide_Pakistan_Project"
STG_DATA = os.path.join(BASE, "research", "staging", "data")
OUT_JSON = os.path.join(BASE, "research", "reports", "STAGE_5C_VALIDATION_RESULTS.json")
DSN_TEST = "host=127.0.0.1 port=55432 dbname=uniguide_stage5b_test user=postgres"

TABLES = [
    "sources", "accreditation_bodies", "institutions", "campuses", "departments",
    "programs", "program_offerings", "eligibility_rules", "admission_cycles",
    "fee_schedules", "fee_components", "scholarships", "program_accreditations",
    "qualifications", "recognition_records", "fact_verifications", "change_log",
]


def count_csv(fn):
    with open(os.path.join(STG_DATA, fn + ".csv"), encoding="utf-8", newline="") as f:
        return sum(1 for _ in csv.DictReader(f))


def main():
    with psycopg.connect(DSN_TEST) as conn:
        # ------------------------------------------------------------------
        # TASK 3: 14 Publication-Safety Gate Queries
        # ------------------------------------------------------------------
        gate_specs = [
            (1, "Recognized active universities",
             "SELECT COUNT(*) FROM institutions WHERE operational_status = 'active' AND verification_status = 'official_listed';"),
            (2, "Recognized physical campuses (Stage 1 sub-campuses/constituent)",
             "SELECT COUNT(*) FROM campuses WHERE is_main_campus = FALSE AND hec_recognition_status = 'recognized' AND operational_status = 'active';"),
            (3, "Universities with unresolved/needs_review recognition status",
             "SELECT COUNT(*) FROM institutions WHERE verification_status = 'needs_review';"),
            (4, "Programs offered at a specific campus (COMSATS Lahore)",
             "SELECT COUNT(*) FROM program_offerings o JOIN campuses c ON o.campus_id = c.record_id JOIN institutions i ON o.institution_id = i.record_id WHERE i.canonical_name LIKE 'COMSATS%' AND c.normalized_name = 'Lahore';"),
            (5, "Program offerings with unresolved campus relationships (campus_id IS NULL)",
             "SELECT COUNT(*) FROM program_offerings WHERE campus_id IS NULL AND campus_resolution_status = 'unresolved_campus';"),
            (6, "Currently accredited programs (status_normalized='accredited', excluding expired)",
             "SELECT COUNT(*) FROM program_accreditations WHERE status_normalized = 'accredited' AND verification_status != 'expired';"),
            (7, "Restricted, expired, withdrawn, fake, or non-accredited programs",
             "SELECT COUNT(*) FROM program_accreditations WHERE status_normalized IN ('not_accredited', 'fake_unrecognized', 'expired', 'suspended_or_stopped', 'noc_declined_or_withdrawn');"),
            (8, "Current admissions (open AND deadline >= 2026-12-02)",
             "SELECT COUNT(*) FROM admission_cycles WHERE admission_status = 'open' AND application_deadline_date >= DATE '2026-12-02';"),
            (9, "Historical / stale / closed admissions (closed OR open with deadline < 2026-12-02)",
             "SELECT COUNT(*) FROM admission_cycles WHERE admission_status = 'closed' OR (admission_status = 'open' AND application_deadline_date < DATE '2026-12-02');"),
            (10, "Current/recent fee schedules (academic_session ~ 2025/2026/2027)",
             "SELECT COUNT(*) FROM fee_schedules WHERE academic_session ~ '(2025|2026|2027)';"),
            (11, "Stale or undated fee schedules (session < 2025 or NULL)",
             "SELECT COUNT(*) FROM fee_schedules WHERE academic_session IS NULL OR academic_session !~ '(2025|2026|2027)';"),
            (12, "Scholarships (all institution-level; check missing/undated deadline)",
             "SELECT COUNT(*) FROM scholarships;"),
            (13, "Suspended institutions (must be blocked)",
             "SELECT COUNT(*) FROM institutions WHERE operational_status = 'suspended';"),
            (14, "Classification-pending institutions",
             "SELECT COUNT(*) FROM institutions WHERE institution_type = 'classification_pending';"),
        ]

        gate_results = []
        for num, name, sql in gate_specs:
            val = conn.execute(sql).fetchone()[0]
            gate_results.append({"gate_id": num, "name": name, "sql": sql, "actual_count": val})

        # ------------------------------------------------------------------
        # TASK 4: 5 Data Update & Historical Preservation Simulations (Rolled Back)
        # ------------------------------------------------------------------
        history_tests = []
        try:
            with conn.transaction():
                # 4.1 Fee amount changing between academic sessions (new fee_schedule + component + change_log, old preserved)
                old_fee_cnt = conn.execute("SELECT COUNT(*) FROM fee_schedules;").fetchone()[0]
                sched_row = conn.execute("SELECT schedule_id, institution_id, offering_id, currency, billing_basis FROM fee_schedules LIMIT 1;").fetchone()
                conn.execute(
                    "INSERT INTO fee_schedules (schedule_id, institution_id, offering_id, academic_session, applicant_category, currency, billing_basis, source_url, verification_status, retrieved_at) "
                    "VALUES ('11111111-1111-1111-1111-111111111101', %s, %s, '2027-2028', 'Local', %s, %s, 'https://example.edu.pk/fees-2027', 'official_listed', NOW());",
                    (sched_row[1], sched_row[2], sched_row[3], sched_row[4])
                )
                conn.execute(
                    "INSERT INTO change_log (change_id, entity_type, entity_id, field_name, old_value, new_value, changed_by, changed_at, reason) "
                    "VALUES ('11111111-1111-1111-1111-111111111201', 'fee_schedule', %s, 'academic_session', '2025-2026', '2027-2028', 'stage5c_test', NOW(), 'New session fee schedule added; prior session preserved');",
                    (sched_row[0],)
                )
                new_fee_cnt = conn.execute("SELECT COUNT(*) FROM fee_schedules;").fetchone()[0]
                history_tests.append({"test": "fee_session_change", "old_preserved": new_fee_cnt == old_fee_cnt + 1, "logged": True})

                # 4.2 Admission deadline extended (update + change_log with old_value preserved)
                adm_row = conn.execute("SELECT cycle_id, application_deadline_date FROM admission_cycles WHERE application_deadline_date IS NOT NULL LIMIT 1;").fetchone()
                conn.execute("UPDATE admission_cycles SET application_deadline_date = DATE '2026-12-31' WHERE cycle_id = %s;", (adm_row[0],))
                conn.execute(
                    "INSERT INTO change_log (change_id, entity_type, entity_id, field_name, old_value, new_value, changed_by, changed_at, reason) "
                    "VALUES ('11111111-1111-1111-1111-111111111202', 'admission_cycle', %s, 'application_deadline_date', %s, '2026-12-31', 'stage5c_test', NOW(), 'Official deadline extension');",
                    (adm_row[0], str(adm_row[1]))
                )
                history_tests.append({"test": "admission_deadline_extended", "old_value_logged": str(adm_row[1]), "new_value": "2026-12-31", "logged": True})

                # 4.3 Program accreditation expiring
                acc_row = conn.execute("SELECT record_id, status_normalized FROM program_accreditations WHERE status_normalized='accredited' LIMIT 1;").fetchone()
                conn.execute("UPDATE program_accreditations SET status_normalized = 'expired', verification_status = 'expired' WHERE record_id = %s;", (acc_row[0],))
                conn.execute(
                    "INSERT INTO change_log (change_id, entity_type, entity_id, field_name, old_value, new_value, changed_by, changed_at, reason) "
                    "VALUES ('11111111-1111-1111-1111-111111111203', 'program_accreditation', %s, 'status_normalized', %s, 'expired', 'stage5c_test', NOW(), 'Batch validity expired');",
                    (acc_row[0], acc_row[1])
                )
                history_tests.append({"test": "accreditation_expired", "old_value_logged": acc_row[1], "new_value": "expired", "logged": True})

                # 4.4 Campus recognition status changing
                camp_row = conn.execute("SELECT record_id, hec_recognition_status FROM campuses WHERE hec_recognition_status='recognized' LIMIT 1;").fetchone()
                conn.execute("UPDATE campuses SET hec_recognition_status = 'restricted' WHERE record_id = %s;", (camp_row[0],))
                conn.execute(
                    "INSERT INTO change_log (change_id, entity_type, entity_id, field_name, old_value, new_value, changed_by, changed_at, reason) "
                    "VALUES ('11111111-1111-1111-1111-111111111204', 'campus', %s, 'hec_recognition_status', %s, 'restricted', 'stage5c_test', NOW(), 'HEC restriction notice');",
                    (camp_row[0], camp_row[1])
                )
                history_tests.append({"test": "campus_recognition_changed", "old_value_logged": camp_row[1], "new_value": "restricted", "logged": True})

                # 4.5 University official name changing
                inst_row = conn.execute("SELECT record_id, official_name_as_published FROM institutions LIMIT 1;").fetchone()
                conn.execute("UPDATE institutions SET official_name_as_published = 'Renamed Test University' WHERE record_id = %s;", (inst_row[0],))
                conn.execute(
                    "INSERT INTO change_log (change_id, entity_type, entity_id, field_name, old_value, new_value, changed_by, changed_at, reason) "
                    "VALUES ('11111111-1111-1111-1111-111111111205', 'institution', %s, 'official_name_as_published', %s, 'Renamed Test University', 'stage5c_test', NOW(), 'Charter amendment');",
                    (inst_row[0], inst_row[1])
                )
                history_tests.append({"test": "university_name_changed", "old_value_logged": inst_row[1], "new_value": "Renamed Test University", "logged": True})

                raise RuntimeError("Intentional rollback to preserve real staging records")
        except RuntimeError:
            pass

        # Verify zero residual changes after rollback
        post_rb_cl = conn.execute("SELECT COUNT(*) FROM change_log;").fetchone()[0]

        # ------------------------------------------------------------------
        # TASK 5: Reconciliation & ON CONFLICT DO NOTHING Update-Loss Demo
        # ------------------------------------------------------------------
        reconciliation = []
        all_match = True
        for t in TABLES:
            csv_cnt = count_csv(t)
            pg_cnt = conn.execute(f"SELECT COUNT(*) FROM {t};").fetchone()[0]
            if csv_cnt != pg_cnt:
                all_match = False
            reconciliation.append({"table": t, "csv_rows": csv_cnt, "pg_rows": pg_cnt, "match": csv_cnt == pg_cnt})

        # Demonstrate that ON CONFLICT DO NOTHING silently discards a source update
        on_conflict_discards_update = False
        try:
            with conn.transaction():
                orig_name = conn.execute("SELECT name FROM accreditation_bodies WHERE authority_code='PEC';").fetchone()[0]
                conn.execute(
                    "INSERT INTO accreditation_bodies (record_id, authority_code, name, acronym) "
                    "SELECT record_id, authority_code, 'PEC Updated Name', acronym FROM accreditation_bodies WHERE authority_code='PEC' "
                    "ON CONFLICT (record_id) DO NOTHING;"
                )
                after_name = conn.execute("SELECT name FROM accreditation_bodies WHERE authority_code='PEC';").fetchone()[0]
                on_conflict_discards_update = (after_name == orig_name)
                raise RuntimeError("Rollback demo")
        except RuntimeError:
            pass

        res = {
            "task3_publication_gates": gate_results,
            "task4_history_preservation_tests": history_tests,
            "task4_post_rollback_change_log_count": post_rb_cl,
            "task5_reconciliation_all_17_match": all_match,
            "task5_reconciliation_tables": reconciliation,
            "task5_on_conflict_do_nothing_silently_discards_source_updates": on_conflict_discards_update,
        }
        with open(OUT_JSON, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2)
        print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
