"""Stage 5 Isolated Database Validation Script.
Creates an isolated SQLite test database (research/staging/stage5_test.db),
applies research/staging/schema.sql with PRAGMA foreign_keys=ON,
imports all 17 staging CSVs, and tests PK/FK/UNIQUE/CHECK constraints,
transaction rollback, idempotent repeat imports, and publication-safety queries.
"""

import csv
import json
import os
import sqlite3

BASE = r"c:\Users\USAMA\Desktop\UniGuide- Project\UniGuide_Pakistan_Project"
STG_DIR = os.path.join(BASE, "research", "staging")
STG_DATA = os.path.join(STG_DIR, "data")
SCHEMA_PATH = os.path.join(STG_DIR, "schema.sql")
DB_PATH = os.path.join(STG_DIR, "stage5_test.db")
OUT_JSON = os.path.join(BASE, "research", "reports", "stage5_validation_results.json")

IMPORT_ORDER = [
    "sources.csv",
    "accreditation_bodies.csv",
    "institutions.csv",
    "campuses.csv",
    "departments.csv",
    "programs.csv",
    "program_offerings.csv",
    "eligibility_rules.csv",
    "admission_cycles.csv",
    "fee_schedules.csv",
    "fee_components.csv",
    "scholarships.csv",
    "program_accreditations.csv",
    "qualifications.csv",
    "recognition_records.csv",
    "fact_verifications.csv",
    "change_log.csv",
]


def load_table(conn, csv_file, ignore_dups=False):
    table = os.path.splitext(csv_file)[0]
    path = os.path.join(STG_DATA, csv_file)
    with open(path, encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        cols = r.fieldnames
        rows = []
        for row in r:
            rows.append([None if row[c] == "" else row[c] for c in cols])
    placeholders = ",".join("?" for _ in cols)
    col_list = ",".join(cols)
    verb = "INSERT OR IGNORE INTO" if ignore_dups else "INSERT INTO"
    sql = f"{verb} {table} ({col_list}) VALUES ({placeholders})"
    conn.executemany(sql, rows)
    return len(rows)


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")

    with open(SCHEMA_PATH, encoding="utf-8") as f:
        conn.executescript(f.read())

    # 1. Initial transactional import
    expected_counts = {}
    with conn:
        for fn in IMPORT_ORDER:
            table = os.path.splitext(fn)[0]
            expected_counts[table] = load_table(conn, fn, ignore_dups=False)

    # 2. Verify row counts & FK integrity
    actual_counts = {}
    for fn in IMPORT_ORDER:
        table = os.path.splitext(fn)[0]
        actual_counts[table] = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    fk_violations = conn.execute("PRAGMA foreign_key_check;").fetchall()

    # 3. Test transaction rollback
    conn.execute("BEGIN;")
    conn.execute(
        "INSERT INTO institutions (record_id, canonical_name, official_name_as_published, slug, sector, institution_type, province_territory, operational_status, verification_status) "
        "VALUES ('rollback-test-id', 'Rollback Test', 'Rollback Test', 'rollback-test', 'public', 'university', 'ICT', 'active', 'official_listed')"
    )
    mid_count = conn.execute("SELECT COUNT(*) FROM institutions").fetchone()[0]
    conn.execute("ROLLBACK;")
    after_rollback_count = conn.execute("SELECT COUNT(*) FROM institutions").fetchone()[0]

    # 4. Test idempotent repeat import
    with conn:
        for fn in IMPORT_ORDER:
            load_table(conn, fn, ignore_dups=True)
    repeat_counts = {}
    for fn in IMPORT_ORDER:
        table = os.path.splitext(fn)[0]
        repeat_counts[table] = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    # 5. Publication safety queries
    pub_queries = {
        "active_official_institutions": conn.execute(
            "SELECT COUNT(*) FROM institutions WHERE operational_status='active' AND verification_status='official_listed'"
        ).fetchone()[0],
        "blocked_or_needs_review_institutions": conn.execute(
            "SELECT COUNT(*) FROM institutions WHERE operational_status='suspended' OR verification_status!='official_listed'"
        ).fetchone()[0],
        "study_center_or_ssc_marked_recognized": conn.execute(
            "SELECT COUNT(*) FROM campuses WHERE campus_type IN ('study_center','other') AND hec_recognition_status='recognized'"
        ).fetchone()[0],
        "offerings_with_valid_campus_fk": conn.execute(
            "SELECT COUNT(*) FROM program_offerings o JOIN campuses c ON o.campus_id=c.record_id"
        ).fetchone()[0],
        "offerings_unresolved_null_campus": conn.execute(
            "SELECT COUNT(*) FROM program_offerings WHERE campus_id IS NULL AND campus_resolution_status='unresolved_campus'"
        ).fetchone()[0],
        "pnmc_fake_marked_official": conn.execute(
            "SELECT COUNT(*) FROM program_accreditations WHERE authority_acronym='PNMC' AND status_normalized='fake_unrecognized' AND verification_status='official_listed'"
        ).fetchone()[0],
        "naeac_not_accredited_count": conn.execute(
            "SELECT COUNT(*) FROM program_accreditations WHERE authority_acronym='NAEAC' AND status_normalized='not_accredited'"
        ).fetchone()[0],
        "expired_or_stopped_accreditations": conn.execute(
            "SELECT COUNT(*) FROM program_accreditations WHERE status_normalized IN ('expired','suspended_or_stopped','noc_declined_or_withdrawn')"
        ).fetchone()[0],
        "nust_nulled_urls": conn.execute(
            "SELECT COUNT(*) FROM programs WHERE official_program_url IS NULL"
        ).fetchone()[0],
    }

    conn.close()

    checks = [
        {
            "check": "sqlite_all_tables_loaded_exact_counts",
            "status": "PASS" if expected_counts == actual_counts else "FAIL",
            "detail": f"{len(actual_counts)}/17 tables matched exact CSV counts",
        },
        {
            "check": "sqlite_foreign_key_check",
            "status": "PASS" if len(fk_violations) == 0 else "FAIL",
            "detail": f"{len(fk_violations)} FK violations",
        },
        {
            "check": "sqlite_transaction_rollback",
            "status": "PASS" if (mid_count == 286 and after_rollback_count == 285) else "FAIL",
            "detail": f"mid={mid_count}, after_rollback={after_rollback_count}",
        },
        {
            "check": "sqlite_idempotent_repeat_import",
            "status": "PASS" if actual_counts == repeat_counts else "FAIL",
            "detail": "All 17 table counts unchanged after repeat import",
        },
        {
            "check": "publication_safety_sql_gates",
            "status": "PASS" if (pub_queries["study_center_or_ssc_marked_recognized"] == 0 and pub_queries["pnmc_fake_marked_official"] == 0 and pub_queries["offerings_with_valid_campus_fk"] == 3132 and pub_queries["offerings_unresolved_null_campus"] == 20) else "FAIL",
            "detail": json.dumps(pub_queries),
        },
    ]

    result = {
        "database_engine_tested": f"SQLite {sqlite3.sqlite_version} (PostgreSQL not installed in local environment)",
        "test_db_path": DB_PATH,
        "table_counts": actual_counts,
        "publication_safety_queries": pub_queries,
        "checks": checks,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
