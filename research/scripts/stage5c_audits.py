"""Stage 5C Tasks 1 & 2: Accreditation Publication Audit (10,788) & Admission Freshness Audit (61).
Reads research/staging/data/*.csv (read-only) and outputs:
- research/reports/STAGE_5C_ACCREDITATION_PUBLICATION_AUDIT.csv
- research/reports/STAGE_5C_ADMISSION_FRESHNESS_AUDIT.csv
- prints exact summary JSON for verification.
"""

import csv
import json
import os
import re
from collections import Counter

BASE = r"c:\Users\USAMA\Desktop\UniGuide- Project\UniGuide_Pakistan_Project"
STG_DATA = os.path.join(BASE, "research", "staging", "data")
REP_DIR = os.path.join(BASE, "research", "reports")
REF_DATE = "2026-12-02"


def read_csv(fn):
    with open(os.path.join(STG_DATA, fn), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(fn, rows):
    path = os.path.join(REP_DIR, fn)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def audit_accreditations():
    accs = read_csv("program_accreditations.csv")
    insts = {r["record_id"]: r["canonical_name"] for r in read_csv("institutions.csv")}
    camps = {r["record_id"]: r["normalized_name"] for r in read_csv("campuses.csv")}

    out_rows = []
    by_reg = Counter()
    by_pub = Counter()
    by_val = Counter()

    for r in accs:
        st = r["status_normalized"]
        ver = r["verification_status"]
        bf = (r.get("batch_from") or "").strip()
        bt = (r.get("batch_to") or "").strip()
        ss = (r.get("session_start") or "").strip()
        se = (r.get("session_end") or "").strip()

        has_dates = any([bf, bt, ss, se])

        # Determine validity_assessment
        if st == "expired" or ver == "expired":
            val_assess = "explicitly_expired"
        elif has_dates:
            # Check if end year < 2026
            end_str = se or bt
            m = re.search(r"(20\d{2}|19\d{2})", end_str)
            if m and int(m.group(1)) < 2026:
                val_assess = "end_year_before_2026_requires_renewal_check"
            else:
                val_assess = "explicit_batch_or_session_bounds"
        else:
            val_assess = "undated_not_permanent"

        # Determine publication_eligibility (strictly independent of verification_status='official_listed')
        if st == "fake_unrecognized":
            pub = "blocked_fake_unrecognized"
        elif st == "not_accredited":
            pub = "blocked_not_accredited"
        elif st in ("expired",) or ver == "expired":
            pub = "blocked_expired"
        elif st in ("suspended_or_stopped", "noc_declined_or_withdrawn"):
            pub = "blocked_suspended_or_withdrawn"
        elif st in ("needs_review", "unknown"):
            pub = "needs_review_or_unverified"
        elif st == "accredited":
            if val_assess in ("explicitly_expired",):
                pub = "blocked_expired"
            elif val_assess == "end_year_before_2026_requires_renewal_check":
                pub = "eligible_accredited_with_historical_bound_warning"
            elif val_assess == "undated_not_permanent":
                pub = "eligible_accredited_undated_caution"
            else:
                pub = "eligible_currently_accredited"
        elif st in ("conditional_or_provisional", "zero_or_interim_phase", "reaccreditation", "under_process", "noc_issued"):
            pub = "eligible_conditional_interim_or_in_process_labelled"
        elif st in ("compliant_listed", "recognized_college"):
            # Never auto-interpreted as accredited!
            pub = "eligible_listed_non_accredited_labelled"
        else:
            pub = "needs_review_or_unverified"

        by_reg[(r["authority_acronym"], pub)] += 1
        by_pub[pub] += 1
        by_val[val_assess] += 1

        out_rows.append({
            "record_id": r["record_id"],
            "authority_acronym": r["authority_acronym"],
            "matched_institution_id": r["matched_institution_id"],
            "matched_institution_name": insts.get(r["matched_institution_id"], ""),
            "matched_campus_id": r["matched_campus_id"],
            "matched_campus_name": camps.get(r["matched_campus_id"], ""),
            "program_title": r["program_title"],
            "status_normalized": st,
            "status_as_published": r["status_as_published"],
            "verification_status": ver,
            "batch_from": bf,
            "batch_to": bt,
            "session_start": ss,
            "session_end": se,
            "validity_assessment": val_assess,
            "publication_eligibility": pub,
            "is_safely_currently_accredited": "1" if pub.startswith("eligible_accredited") or pub == "eligible_currently_accredited" else "0",
        })

    write_csv("STAGE_5C_ACCREDITATION_PUBLICATION_AUDIT.csv", out_rows)
    return {
        "total_accreditations": len(out_rows),
        "publication_eligibility_counts": dict(by_pub),
        "validity_assessment_counts": dict(by_val),
        "by_regulator_and_eligibility": {f"{k[0]}|{k[1]}": v for k, v in sorted(by_reg.items())},
    }


def audit_admissions():
    adms = read_csv("admission_cycles.csv")
    insts = {r["record_id"]: r["canonical_name"] for r in read_csv("institutions.csv")}
    offs = {r["offering_id"]: r for r in read_csv("program_offerings.csv")}
    camps = {r["record_id"]: r["normalized_name"] for r in read_csv("campuses.csv")}

    out_rows = []
    by_fresh = Counter()

    for r in adms:
        st = r["admission_status"]
        open_d = (r.get("application_open_date") or "").strip()
        close_d = (r.get("application_deadline_date") or "").strip()
        sess = (r.get("academic_session") or "").strip()
        oid = (r.get("offering_id") or "").strip()
        cid = offs[oid]["campus_id"] if oid in offs else ""
        cname = camps.get(cid, "") if cid else ""

        if st == "closed":
            if close_d and close_d < "2026-01-01":
                fresh = "historical"
            else:
                fresh = "closed"
        elif st == "not_announced":
            fresh = "unknown_not_announced"
        elif st == "announced":
            if open_d and open_d > REF_DATE:
                fresh = "upcoming"
            elif close_d and close_d < REF_DATE:
                fresh = "stale_announced_past_deadline"
            elif not open_d and not close_d:
                fresh = "unknown_undated"
            else:
                fresh = "upcoming"
        elif st == "open":
            if close_d and close_d < REF_DATE:
                fresh = "stale_open_claim"
            elif close_d and close_d >= REF_DATE:
                if open_d and open_d > REF_DATE:
                    fresh = "upcoming"
                else:
                    fresh = "currently_open"
            else:
                # Missing closing date cannot imply open admission
                fresh = "unknown_undated_open_claim"
        else:
            fresh = "unknown_undated"

        by_fresh[(st, fresh)] += 1
        out_rows.append({
            "cycle_id": r["cycle_id"],
            "institution_id": r["institution_id"],
            "institution_name": insts.get(r["institution_id"], ""),
            "offering_id": oid,
            "campus_id": cid,
            "campus_name": cname,
            "academic_session": sess,
            "cycle_name": r["cycle_name"],
            "application_open_date": open_d,
            "application_deadline_date": close_d,
            "original_admission_status": st,
            "audit_freshness": fresh,
            "source_url": r["source_url"],
            "retrieved_at": r["retrieved_at"],
        })

    write_csv("STAGE_5C_ADMISSION_FRESHNESS_AUDIT.csv", out_rows)
    return {
        "total_admission_cycles": len(out_rows),
        "reference_date": REF_DATE,
        "status_vs_freshness": {f"{k[0]} -> {k[1]}": v for k, v in sorted(by_fresh.items())},
    }


if __name__ == "__main__":
    res = {
        "task1_accreditations": audit_accreditations(),
        "task2_admissions": audit_admissions(),
    }
    print(json.dumps(res, indent=2))
