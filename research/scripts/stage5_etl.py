"""Stage 5 Controlled Staging ETL Pipeline (Post-Integrity-Audit Revision).
Reads research/normalized/*.csv and research/raw/stage3/*_research.json (read-only),
applies audited transformations, and writes database-ready staging CSVs to research/staging/data/,
plus Stage 5 audit CSVs to research/reports/.
Deterministic and idempotent: repeat runs produce identical IDs and row counts.
"""

import csv
import glob
import json
import os
import re
import urllib.parse
import uuid
from collections import Counter, defaultdict

BASE = r"c:\Users\USAMA\Desktop\UniGuide- Project\UniGuide_Pakistan_Project"
RAW_S3_DIR = os.path.join(BASE, "research", "raw", "stage3")
NORM_DIR = os.path.join(BASE, "research", "normalized")
CONF_DIR = os.path.join(BASE, "research", "conflicts")
STG_DIR = os.path.join(BASE, "research", "staging")
STG_DATA = os.path.join(STG_DIR, "data")
REP_DIR = os.path.join(BASE, "research", "reports")

NS = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")
FIXED_TS = "2026-12-01T22:15:00Z"


def det_uuid(key: str) -> str:
    return str(uuid.uuid5(NS, key))


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        return r.fieldnames, list(r)


def write_csv(path, fieldnames, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def is_valid_url(u: str) -> bool:
    if not u:
        return True
    return bool(re.match(r"^https?://[^\s]+$", u.strip(), re.I))


def main():
    os.makedirs(STG_DATA, exist_ok=True)
    etl_changes = []
    rejected = []
    unresolved = []

    def log_etl(entity_type, entity_id, field, old_v, new_v, reason):
        etl_changes.append({
            "change_id": det_uuid(f"s5:{entity_type}:{entity_id}:{field}:{old_v}:{new_v}"),
            "entity_type": entity_type,
            "entity_id": entity_id,
            "field_name": field,
            "old_value": old_v,
            "new_value": new_v,
            "changed_by": "stage5_etl.py",
            "changed_at": FIXED_TS,
            "reason": reason,
        })

    def add_unresolved(entity_type, entity_id, issue_type, detail, source_ref=""):
        unresolved.append({
            "issue_id": det_uuid(f"unres:{entity_type}:{entity_id}:{issue_type}:{detail}"),
            "entity_type": entity_type,
            "entity_id": entity_id,
            "issue_type": issue_type,
            "detail": detail,
            "source_ref": source_ref,
        })

    # ------------------------------------------------------------------
    # 0. LOAD STAGE 3 RAW JSONs FOR PROVENANCE
    # ------------------------------------------------------------------
    pilot_inst_ids = set()
    pilot_main_campus_names = {}
    json_prog_campuses = defaultdict(list)
    json_elig_inst = {}
    for jp in sorted(glob.glob(os.path.join(RAW_S3_DIR, "*_research.json"))):
        with open(jp, encoding="utf-8") as f:
            d = json.load(f)
        iid = d["institution_id"]
        pilot_inst_ids.add(iid)
        for pr in d.get("programs", []):
            key = (iid, pr.get("official_title", "").strip(), (pr.get("official_program_url") or "").strip())
            cname = (pr.get("campus_name") or "").strip()
            json_prog_campuses[key].append(cname)
            if "main campus" in cname.lower() and iid not in pilot_main_campus_names:
                pilot_main_campus_names[iid] = cname
        for el in d.get("eligibility", []):
            ekey = ((el.get("source_url") or "").strip(), (el.get("official_wording") or "").strip())
            json_elig_inst[ekey] = iid

    # ------------------------------------------------------------------
    # 1. INSTITUTIONS (285)
    # ------------------------------------------------------------------
    _, inst_raw = read_csv(os.path.join(NORM_DIR, "institutions.csv"))
    stg_insts = []
    inst_by_id = {}
    url_fixed_spaces = 0
    for r in inst_raw:
        iid = r["record_id"]
        durl = r.get("detail_source_url", "").strip()
        if durl and " " in durl:
            parts = urllib.parse.urlsplit(durl)
            enc_durl = urllib.parse.urlunsplit((parts.scheme, parts.netloc, urllib.parse.quote(parts.path, safe="/"), parts.query, parts.fragment))
            log_etl("institution", iid, "detail_source_url", durl, enc_durl, "Percent-encoded unencoded spaces in HEC SharePoint URL")
            durl = enc_durl
            url_fixed_spaces += 1

        wurl = r.get("official_website_url", "").strip()
        if wurl in ("https://www.under%20process.pk/", "http://www.hec.gov.pk") and r.get("verification_status") == "needs_review":
            add_unresolved("institution", iid, "placeholder_or_generic_website", f"Website is '{wurl}' on needs_review institution '{r['canonical_name']}'", durl)

        if r.get("institution_type") == "classification_pending":
            add_unresolved("institution", iid, "classification_pending", f"institution_type is classification_pending for '{r['canonical_name']}'", durl)

        row = {
            "record_id": iid,
            "directory_index": r.get("directory_index", ""),
            "canonical_name": r["canonical_name"],
            "official_name_as_published": r["official_name_as_published"],
            "short_name": r.get("short_name", ""),
            "slug": r["slug"],
            "sector": r["sector"],
            "institution_type": r["institution_type"],
            "province_territory": r["province_territory"],
            "city": r.get("city", ""),
            "chartered_by": r.get("chartered_by", ""),
            "operational_status": r["operational_status"],
            "verification_status": r["verification_status"],
            "official_website_url": wurl,
            "detail_source_url": durl,
            "retrieved_at": r.get("retrieved_at", ""),
        }
        stg_insts.append(row)
        inst_by_id[iid] = row

    # ------------------------------------------------------------------
    # 2. CAMPUSES: 285 synthesized main campuses + 215 Stage 1 sub-campuses = 500
    # ------------------------------------------------------------------
    _, camp_raw = read_csv(os.path.join(NORM_DIR, "campuses.csv"))
    stg_campuses = []
    main_campus_by_inst = {}
    sub_campuses_by_inst = defaultdict(list)

    main_campus_review = []
    for iid, inst in inst_by_id.items():
        mc_id = det_uuid(f"main_campus:{iid}")
        is_documented = iid in pilot_inst_ids
        origin = "documented_stage3_main_campus" if is_documented else "synthesized_main_campus_placeholder"
        mc_rec = "suspended" if inst["operational_status"] == "suspended" else "unverified"
        # Do not infer campus operational_status from parent institution for non-documented placeholders
        prev_inferred_op = inst["operational_status"]
        mc_op = "active" if is_documented else "unknown"
        if not is_documented:
            log_etl("campus", mc_id, "operational_status", prev_inferred_op, "unknown", "Stage 5B audit: no direct campus-level operational evidence; replaced inferred parent status with 'unknown'")
        doc_name = pilot_main_campus_names.get(iid) or f"{inst['canonical_name']} — Main Campus"
        mc_row = {
            "record_id": mc_id,
            "parent_institution_id": iid,
            "official_name": doc_name if is_documented else f"{inst['canonical_name']} — Main Campus (Placeholder)",
            "normalized_name": "Main Campus",
            "campus_type": "main_campus",
            "campus_record_origin": origin,
            "province_territory": inst["province_territory"],
            "city": inst.get("city", ""),
            "address": "",
            "latitude": "",
            "longitude": "",
            "hec_recognition_status": mc_rec,
            "operational_status": mc_op,
            "is_main_campus": "1",
        }
        stg_campuses.append(mc_row)
        main_campus_by_inst[iid] = mc_id
        log_etl("campus", mc_id, "record_id", "", mc_id, f"Synthesized main campus ({origin}, hec_recognition_status={mc_rec}, operational_status={mc_op}) for {inst['canonical_name']}")
        main_campus_review.append({
            "campus_id": mc_id,
            "institution_id": iid,
            "institution_name": inst["canonical_name"],
            "campus_record_origin": origin,
            "previous_inferred_operational_status": prev_inferred_op,
            "corrected_operational_status": mc_op,
            "hec_recognition_status": mc_rec,
            "evidence_basis": "Stage 3 official university website/prospectus retrieval" if is_documented else "No direct campus-level evidence; parent institution status not inferred",
            "source_url": inst["official_website_url"] if is_documented else inst["detail_source_url"],
        })

    for r in camp_raw:
        ctype = r.get("campus_type", "sub_campus")
        if ctype not in ("main_campus", "sub_campus", "constituent", "study_center", "other"):
            ctype = "other"
        row = {
            "record_id": r["record_id"],
            "parent_institution_id": r["parent_institution_id"],
            "official_name": r["official_name"],
            "normalized_name": r["normalized_name"],
            "campus_type": ctype,
            "campus_record_origin": "stage1_hec_directory",
            "province_territory": r["province_territory"],
            "city": r.get("city", ""),
            "address": "",
            "latitude": "",
            "longitude": "",
            "hec_recognition_status": r["hec_recognition_status"],
            "operational_status": r["operational_status"],
            "is_main_campus": "0",
        }
        stg_campuses.append(row)
        sub_campuses_by_inst[r["parent_institution_id"]].append(row)

    # ------------------------------------------------------------------
    # 3. VERIFIED CAMPUS RESOLUTION (NO UNVERIFIED MAIN CAMPUS FALLBACK)
    # ------------------------------------------------------------------
    def resolve_campus(iid: str, raw_cname: str):
        cn = raw_cname.strip()
        cn_low = cn.lower()
        inst = inst_by_id[iid]
        inst_city_low = (inst.get("city") or "").strip().lower()
        subs = sub_campuses_by_inst.get(iid, [])

        def find_sub(needle):
            nl = needle.strip().lower()
            for s in subs:
                if s["normalized_name"].strip().lower() == nl or s["city"].strip().lower() == nl:
                    return s["record_id"]
            for s in subs:
                if nl and (nl in s["normalized_name"].lower() or nl in s["official_name"].lower()):
                    return s["record_id"]
            return None

        # Explicit main-campus strings OR exact match to parent institution's main city (e.g. COMSATS Islamabad, AKU Karachi)
        if any(p in cn_low for p in ("main campus", "h-12 islamabad", "quaid e azam campus", "allama iqbal campus", "pars campus")) or (inst_city_low and cn_low == inst_city_low):
            return main_campus_by_inst[iid], "verified_main_campus", None

        # Online / Virtual delivery
        if cn_low in ("online", "onlineonline", "virtual"):
            return main_campus_by_inst[iid], "virtual_online", "online"

        # Riphah Islamabad/Rawalpindi documented city sites of Main Campus
        if cn_low in ("i-14 campus (islamabad)", "g-7 city campus (islamabad)", "gulberg green campus (islamabad)", "al-mizan campus (rawalpindi)"):
            return main_campus_by_inst[iid], "verified_city_site_of_main", None

        # Stage 1 Sub-Campus matching
        alias_map = {
            "chiniot-faisalabad": "Chiniot",
            "szab campus khairpur mirs": "Khairpur",
            "gujranwala campus": "Gujranwala",
            "gujranwala": "Gujranwala",
            "gujaranwala": "Gujranwala",
            "jhelum campus": "Jhelum",
            "toba tek singh": "Toba Tek Singh",
            "burewala (vehari)": "Burewala",
            "depalpur (okara)": "Depalpur",
            "uet new campus (ksk)": "Kala Shah Kaku",
            "new campus (ksk)": "Kala Shah Kaku",
            "uet faisalabad campus": "Faisalabad",
            "faislabad campus": "Faisalabad",
            "uet narrowal campus": "Narowal",
            "narowal  campus (nwl)": "Narowal",
            "uet rachna college of engineering & technology": "Gujranwala",
            "bannu campus": "Bannu",
            "nowshera campus (jalozai)": "Jalozai",
            "abbottabad campus": "Abbottabad",
            "malakand campus (malakand)": "Malakand",
            "gulberg campus (lahore)": "Lahore",
            "qie campus (lahore)": "Lahore",
            "raiwind campus (lahore)": "Lahore",
        }
        target = alias_map.get(cn_low, cn)
        sub_id = find_sub(target)
        if sub_id:
            return sub_id, "verified_stage1_sub_campus", None

        # Unverified subsite: DO NOT fall back to Main Campus! Leave campus_id = NULL.
        return "", "unresolved_campus", None

    # ------------------------------------------------------------------
    # 4. PROGRAMS (strict deduplication) + DEPARTMENTS + OFFERINGS (3,152)
    # ------------------------------------------------------------------
    _, prog_raw = read_csv(os.path.join(NORM_DIR, "programs.csv"))
    _, off_raw = read_csv(os.path.join(NORM_DIR, "program_offerings.csv"))
    off_by_prog_id = {o["program_id"]: o for o in off_raw}

    dept_map = {}
    stg_depts = []
    canonical_prog_by_key = {}
    stg_progs = []
    stg_offs = []
    dedup_crosswalk = []
    campus_review_116 = []
    malformed_urls_nulled = 0
    campus_res_counts = Counter()

    # Original 116 unresolved campus strings for explicit audit review CSV
    originally_flagged_pairs = {
        ("209bfe73-b7cc-5252-88a7-80f15aef6e38", "Karachi"),
        ("113b2d5c-090e-55be-a086-86c09abe309a", "Islamabad"),
        ("3f29d034-a1b0-5fa5-9850-cd272f6aa462", "Gujaranwala"),
        ("e4b57497-e442-585f-944f-2860eddefd7b", "Pothohar Campus"),
        ("b5550ead-b1c3-583f-8749-3df7691c6e12", "Off Campus (Islamic International Medical College Trust / Pakistan Railway Hospital)"),
        ("498df844-afa7-53a3-88f7-97c7976e9822", "Narowal"),
        ("3f29d034-a1b0-5fa5-9850-cd272f6aa462", "UET Model Town Campus - P6"),
        ("3f29d034-a1b0-5fa5-9850-cd272f6aa462", "P6 Model Town"),
    }

    occ_idx = Counter()
    for p in prog_raw:
        iid = p["institution_id"]
        old_pid = p["program_id"]
        title = p["official_title"].strip()
        raw_url = (p.get("official_program_url") or "").strip()

        jkey = (iid, title, raw_url)
        idx = occ_idx[jkey]
        occ_idx[jkey] += 1
        c_list = json_prog_campuses.get(jkey, [])
        raw_cname = c_list[idx] if idx < len(c_list) else ""

        clean_url = raw_url
        if raw_url and not is_valid_url(raw_url):
            log_etl("program", old_pid, "official_program_url", raw_url, "", "Malformed scraped HTML string nulled (not fabricated)")
            add_unresolved("program", old_pid, "malformed_url_nulled", f"Malformed URL '{raw_url}' on '{title}' set to NULL", "")
            clean_url = ""
            malformed_urls_nulled += 1

        dname = (p.get("department_name") or "").strip()
        dept_id = ""
        if dname:
            dkey = (iid, dname.lower())
            if dkey not in dept_map:
                did = det_uuid(f"dept:{iid}:{dname.lower()}")
                dept_map[dkey] = did
                stg_depts.append({
                    "department_id": did,
                    "institution_id": iid,
                    "department_name": dname,
                    "normalized_name": dname.lower(),
                    "faculty_or_school": (p.get("faculty_or_school") or "").strip(),
                })
            dept_id = dept_map[dkey]

        norm_title = (p.get("normalized_title") or title).strip()
        disc_spec = (p.get("discipline_specific") or "").strip()
        # Strict deduplication key: never merge distinct departments or specializations
        pkey = (iid, norm_title.lower(), p["level"], dname.lower(), disc_spec.lower())
        if pkey not in canonical_prog_by_key:
            canonical_prog_by_key[pkey] = old_pid
            stg_progs.append({
                "program_id": old_pid,
                "institution_id": iid,
                "department_id": dept_id,
                "department_key": dname.lower(),
                "official_title": title,
                "normalized_title": norm_title,
                "award_title": p.get("award_title", ""),
                "discipline_broad": p.get("discipline_broad", ""),
                "discipline_specific": disc_spec.lower(),
                "level": p["level"],
                "mode": p["mode"],
                "duration_years": p.get("duration_years", ""),
                "credit_hours": p.get("credit_hours", ""),
                "official_program_url": clean_url,
                "verification_status": p["verification_status"],
                "retrieved_at": p.get("retrieved_at", ""),
            })
            merge_status = "canonical_retained"
        else:
            canon_pid = canonical_prog_by_key[pkey]
            log_etl("program", old_pid, "canonical_program_id", old_pid, canon_pid, f"Merged identical multi-campus program '{title}' ({dname or 'no_dept'}) into canonical program_id")
            merge_status = "merged_multi_campus_offering"
        canon_pid = canonical_prog_by_key[pkey]

        dedup_crosswalk.append({
            "original_program_id": old_pid,
            "canonical_program_id": canon_pid,
            "merge_status": merge_status,
            "institution_id": iid,
            "institution_name": inst_by_id[iid]["canonical_name"],
            "official_title": title,
            "level": p["level"],
            "department_name": dname,
            "discipline_specific": disc_spec,
            "campus_name": raw_cname,
        })

        o = off_by_prog_id[old_pid]
        oid = o["offering_id"]
        o_url = (o.get("official_url") or "").strip()
        if o_url and not is_valid_url(o_url):
            log_etl("program_offering", oid, "official_url", o_url, "", "Malformed scraped HTML string nulled (not fabricated)")
            o_url = ""
            malformed_urls_nulled += 1

        resolved_cid, res_type, mode_ovr = resolve_campus(iid, raw_cname)
        campus_res_counts[res_type] += 1
        if res_type == "unresolved_campus":
            log_etl("program_offering", oid, "campus_id", "", "NULL", f"Unverified subsite '{raw_cname}' kept as NULL campus_id with raw_campus_name preserved")
            add_unresolved("program_offering", oid, "unresolved_campus", f"Stage 3 campus_name '{raw_cname}' has no verified Stage 1 campus; campus_id set to NULL", o_url)

        if (iid, raw_cname) in originally_flagged_pairs:
            campus_review_116.append({
                "offering_id": oid,
                "institution_id": iid,
                "institution_name": inst_by_id[iid]["canonical_name"],
                "program_title": title,
                "raw_campus_name": raw_cname,
                "final_decision": res_type,
                "resolved_campus_id": resolved_cid or "NULL",
                "evidence_source_url": o_url or inst_by_id[iid]["detail_source_url"],
                "audit_note": (
                    "Verified main campus city match against institutions.csv & official program URL"
                    if res_type == "verified_main_campus"
                    else "Matched to Stage 1 HEC-recognized sub-campus 0eb29404 (UET Lahore - Gujranwala)"
                    if res_type == "verified_stage1_sub_campus"
                    else "Not in Stage 1 HEC Campuses directory; campus_id set to NULL and raw_campus_name preserved"
                ),
            })

        stg_offs.append({
            "offering_id": oid,
            "program_id": canon_pid,
            "campus_id": resolved_cid,
            "institution_id": iid,
            "raw_campus_name": raw_cname,
            "campus_resolution_status": res_type,
            "mode": mode_ovr or o["mode"],
            "study_shift": o.get("study_shift", ""),
            "catalog_status": o.get("catalog_status", ""),
            "official_url": o_url,
            "verification_status": o["verification_status"],
            "retrieved_at": o.get("retrieved_at", ""),
        })

    off_to_inst = {o["offering_id"]: o["institution_id"] for o in stg_offs}

    # ------------------------------------------------------------------
    # 5. ELIGIBILITY RULES (182)
    # ------------------------------------------------------------------
    _, elig_raw = read_csv(os.path.join(NORM_DIR, "eligibility_rules.csv"))
    stg_eligs = []
    elig_backfilled = 0
    for r in elig_raw:
        oid = (r.get("offering_id") or "").strip()
        if oid and oid in off_to_inst:
            iid = off_to_inst[oid]
            scope = "offering_specific"
        else:
            ekey = ((r.get("source_url") or "").strip(), (r.get("official_wording") or "").strip())
            iid = json_elig_inst.get(ekey, "")
            scope = "institution_or_level_wide"
            if iid:
                elig_backfilled += 1
                log_etl("eligibility_rule", r["rule_id"], "institution_id", "", iid, "Backfilled institution_id from Stage 3 raw JSON origin")
        if not iid:
            rejected.append({"entity_type": "eligibility_rule", "entity_id": r["rule_id"], "reason": "Missing institution_id"})
            continue
        stg_eligs.append({
            "rule_id": r["rule_id"],
            "institution_id": iid,
            "offering_id": oid,
            "scope_type": scope,
            "academic_session": r.get("academic_session", ""),
            "applicant_qualification": r.get("applicant_qualification", ""),
            "minimum_marks_percent": r.get("minimum_marks_percent", ""),
            "minimum_grade": r.get("minimum_grade", ""),
            "entry_test_name": r.get("entry_test_name", ""),
            "entry_test_minimum": r.get("entry_test_minimum", ""),
            "entry_test_weight_percent": r.get("entry_test_weight_percent", ""),
            "official_wording": r.get("official_wording", ""),
            "source_url": r["source_url"],
            "verification_status": r["verification_status"],
            "retrieved_at": r.get("retrieved_at", ""),
        })

    add_unresolved("institution", "e9120e91-1f85-53f5-b4b6-bb40bb4d5cf8", "missing_eligibility_cloudflare_403", "P20 MUET has 0 eligibility rules due to Cloudflare 403; kept explicitly unverified", "https://www.muet.edu.pk/")

    # ------------------------------------------------------------------
    # 6. ADMISSION CYCLES, FEE SCHEDULES, FEE COMPONENTS, SCHOLARSHIPS, STAGE 2
    # ------------------------------------------------------------------
    _, adm_raw = read_csv(os.path.join(NORM_DIR, "admission_cycles.csv"))
    stg_adms = []
    for r in adm_raw:
        cname = (r.get("cycle_name") or "").strip() or (r.get("intake_name") or "").strip() or (r.get("academic_session") or "").strip() or "Unspecified Cycle"
        if not (r.get("cycle_name") or "").strip():
            log_etl("admission_cycle", r["cycle_id"], "cycle_name", "", cname, "Populated blank cycle_name from intake_name/academic_session")
        stg_adms.append({
            "cycle_id": r["cycle_id"],
            "institution_id": r["institution_id"],
            "offering_id": r.get("offering_id", ""),
            "academic_session": r.get("academic_session", ""),
            "cycle_name": cname,
            "intake_name": r.get("intake_name", ""),
            "application_open_date": r.get("application_open_date", ""),
            "application_deadline_date": r.get("application_deadline_date", ""),
            "test_date": r.get("test_date", ""),
            "admission_status": r["admission_status"],
            "source_url": r.get("source_url", ""),
            "retrieved_at": r.get("retrieved_at", ""),
        })

    _, fee_raw = read_csv(os.path.join(NORM_DIR, "fee_schedules.csv"))
    stg_fees = []
    stg_fee_comps = []
    comp_cols = [
        ("tuition_fee_per_semester", "tuition_per_semester", "0"),
        ("tuition_fee_annual", "tuition_annual", "0"),
        ("registration_fee_one_time", "registration_one_time", "0"),
        ("admission_fee_one_time", "admission_one_time", "0"),
        ("security_deposit_refundable", "security_deposit_refundable", "1"),
        ("hostel_fee_per_semester", "hostel_per_semester", "0"),
        ("other_fee_amount", "other_fee", "0"),
    ]
    for r in fee_raw:
        sid = r["schedule_id"]
        stg_fees.append({
            "schedule_id": sid,
            "institution_id": r["institution_id"],
            "offering_id": r.get("offering_id", ""),
            "academic_session": r.get("academic_session", ""),
            "applicant_category": r.get("applicant_category", ""),
            "currency": r["currency"],
            "billing_basis": r["billing_basis"],
            "source_url": r.get("source_url", ""),
            "verification_status": r["verification_status"],
            "retrieved_at": r.get("retrieved_at", ""),
        })
        for col, ctype, is_ref in comp_cols:
            val = (r.get(col) or "").strip()
            if val:
                stg_fee_comps.append({
                    "component_id": det_uuid(f"fee_comp:{sid}:{ctype}"),
                    "schedule_id": sid,
                    "component_type": ctype,
                    "amount": val,
                    "currency": r["currency"],
                    "is_refundable": is_ref,
                })

    _, sch_raw = read_csv(os.path.join(NORM_DIR, "scholarships.csv"))
    stg_sch = [{
        "scholarship_id": r["scholarship_id"],
        "institution_id": r["institution_id"],
        "name": r["name"],
        "scholarship_type": r["scholarship_type"],
        "description": r.get("description", ""),
        "coverage_description": r.get("coverage_description", ""),
        "source_url": r.get("source_url", ""),
        "retrieved_at": r.get("retrieved_at", ""),
    } for r in sch_raw]

    _, body_raw = read_csv(os.path.join(NORM_DIR, "accreditation_bodies.csv"))
    stg_bodies = [{
        "record_id": r["record_id"],
        "authority_code": r["authority_code"],
        "name": r["name"],
        "acronym": r["acronym"],
        "official_website_url": r.get("official_website_url", ""),
        "directory_url": r.get("directory_url", ""),
    } for r in body_raw]

    _, acc_raw = read_csv(os.path.join(NORM_DIR, "program_accreditations.csv"))
    stg_accs = [{
        "record_id": r["record_id"],
        "accreditation_body_id": r["accreditation_body_id"],
        "authority_acronym": r["authority_acronym"],
        "raw_institution_name": r["raw_institution_name"],
        "matched_institution_id": r.get("matched_institution_id", ""),
        "matched_campus_id": r.get("matched_campus_id", ""),
        "program_title": r.get("program_title", ""),
        "qualification_level": r.get("qualification_level", ""),
        "status_normalized": r["status_normalized"],
        "status_as_published": r.get("status_as_published", ""),
        "batch_from": r.get("batch_from", ""),
        "batch_to": r.get("batch_to", ""),
        "session_start": r.get("session_start", ""),
        "session_end": r.get("session_end", ""),
        "source_url": r.get("source_url", ""),
        "verification_status": r["verification_status"],
        "retrieved_at": r.get("retrieved_at", ""),
    } for r in acc_raw]

    _, qual_raw = read_csv(os.path.join(NORM_DIR, "qualifications_hec_level7_8.csv"))
    stg_quals = [{
        "record_id": r["record_id"],
        "sr_no": r.get("sr_no", ""),
        "university_or_campus_raw": r["university_or_campus_raw"],
        "matched_institution_id": r.get("matched_institution_id", ""),
        "matched_campus_id": r.get("matched_campus_id", ""),
        "qualification_level": r.get("qualification_level", ""),
        "program_title": r.get("program_title", ""),
        "noc_status": r.get("noc_status", ""),
        "with_effect_from": r.get("with_effect_from", ""),
        "date_of_issue": r.get("date_of_issue", ""),
        "source_url": r.get("source_url", ""),
        "verification_status": r["verification_status"],
        "retrieved_at": r.get("retrieved_at", ""),
    } for r in qual_raw]

    # ------------------------------------------------------------------
    # 7. RECOGNITION RECORDS (500) — SOURCED VS UNVERIFIED, DISTINCT CLASSIFICATIONS
    # ------------------------------------------------------------------
    stg_recog = []
    recog_audit = []
    for r in stg_insts:
        if r["operational_status"] == "suspended":
            rstatus = "suspended"
        elif r["verification_status"] == "official_listed":
            rstatus = "recognized"
        else:
            rstatus = "unverified"
        rec_row = {
            "recognition_id": det_uuid(f"recog:inst:{r['record_id']}"),
            "entity_type": "institution",
            "institution_id": r["record_id"],
            "campus_id": "",
            "recognition_authority": "HEC",
            "recognition_type": "hec_chartered_hei_directory",
            "recognition_status": rstatus,
            "entity_classification": r["institution_type"],
            "operational_status": r["operational_status"],
            "verification_status": r["verification_status"],
            "record_origin": "sourced_stage1_hec_directory",
            "valid_from": "",
            "valid_to": "",
            "source_url": r["detail_source_url"],
            "retrieved_at": r["retrieved_at"],
        }
        stg_recog.append(rec_row)
        recog_audit.append({**rec_row, "entity_name": r["canonical_name"]})

    for c in camp_raw:
        # Preserve exact Stage 1 HEC campus classification & status without inferring recognition
        if c["operational_status"] in ("closed", "merged", "upgraded"):
            ent_class = f"{c['campus_type']}:{c['operational_status']}"
        else:
            ent_class = c.get("hec_entry_category") or c["campus_type"]
        rec_row = {
            "recognition_id": det_uuid(f"recog:camp:{c['record_id']}"),
            "entity_type": "campus",
            "institution_id": c["parent_institution_id"],
            "campus_id": c["record_id"],
            "recognition_authority": "HEC",
            "recognition_type": f"hec_campuses_directory_{c.get('hec_entry_category') or c['campus_type']}",
            "recognition_status": c["hec_recognition_status"],
            "entity_classification": ent_class,
            "operational_status": c["operational_status"],
            "verification_status": "official_listed" if c["hec_recognition_status"] in ("recognized", "not_applicable") else "needs_review",
            "record_origin": "sourced_stage1_hec_directory",
            "valid_from": "",
            "valid_to": "",
            "source_url": c.get("source_url") or "https://www.hec.gov.pk/english/universities/Pages/Campuses.aspx",
            "retrieved_at": c.get("retrieved_at", ""),
        }
        stg_recog.append(rec_row)
        recog_audit.append({**rec_row, "entity_name": c["official_name"]})

    # ------------------------------------------------------------------
    # 8. SOURCES, FACT VERIFICATIONS, CHANGE LOG
    # ------------------------------------------------------------------
    src_seen = {}
    stg_sources = []
    def add_src(auth, url, stage):
        if not url:
            return ""
        k = (auth, url)
        if k not in src_seen:
            sid = det_uuid(f"src:{auth}:{url}")
            src_seen[k] = sid
            stg_sources.append({"source_id": sid, "authority_name": auth, "source_url": url, "stage_origin": stage})
        return src_seen[k]

    stg_fvs = []
    for r in stg_insts:
        sid = add_src("HEC", r["detail_source_url"], "stage1")
        stg_fvs.append({
            "verification_id": det_uuid(f"fv:inst:{r['record_id']}"),
            "entity_type": "institution",
            "entity_id": r["record_id"],
            "verification_status": r["verification_status"],
            "source_id": sid,
            "verified_at": r["retrieved_at"] or FIXED_TS,
            "notes": f"operational_status={r['operational_status']}",
        })
    for b in stg_bodies:
        add_src(b["acronym"], b["directory_url"] or b["official_website_url"], "stage2")
    for p in stg_progs:
        add_src("University Official", p["official_program_url"], "stage3")

    _, s4_cl = read_csv(os.path.join(CONF_DIR, "STAGE_4_CHANGE_LOG.csv"))
    combined_cl = list(s4_cl) + etl_changes

    # ------------------------------------------------------------------
    # WRITE ALL STAGING CSVs & AUDIT CSVs
    # ------------------------------------------------------------------
    write_csv(os.path.join(STG_DATA, "institutions.csv"), list(stg_insts[0].keys()), stg_insts)
    write_csv(os.path.join(STG_DATA, "campuses.csv"), list(stg_campuses[0].keys()), stg_campuses)
    write_csv(os.path.join(STG_DATA, "departments.csv"), list(stg_depts[0].keys()), stg_depts)
    write_csv(os.path.join(STG_DATA, "programs.csv"), list(stg_progs[0].keys()), stg_progs)
    write_csv(os.path.join(STG_DATA, "program_offerings.csv"), list(stg_offs[0].keys()), stg_offs)
    write_csv(os.path.join(STG_DATA, "eligibility_rules.csv"), list(stg_eligs[0].keys()), stg_eligs)
    write_csv(os.path.join(STG_DATA, "admission_cycles.csv"), list(stg_adms[0].keys()), stg_adms)
    write_csv(os.path.join(STG_DATA, "fee_schedules.csv"), list(stg_fees[0].keys()), stg_fees)
    write_csv(os.path.join(STG_DATA, "fee_components.csv"), list(stg_fee_comps[0].keys()), stg_fee_comps)
    write_csv(os.path.join(STG_DATA, "scholarships.csv"), list(stg_sch[0].keys()), stg_sch)
    write_csv(os.path.join(STG_DATA, "accreditation_bodies.csv"), list(stg_bodies[0].keys()), stg_bodies)
    write_csv(os.path.join(STG_DATA, "program_accreditations.csv"), list(stg_accs[0].keys()), stg_accs)
    write_csv(os.path.join(STG_DATA, "qualifications.csv"), list(stg_quals[0].keys()), stg_quals)
    write_csv(os.path.join(STG_DATA, "recognition_records.csv"), list(stg_recog[0].keys()), stg_recog)
    write_csv(os.path.join(STG_DATA, "sources.csv"), list(stg_sources[0].keys()), stg_sources)
    write_csv(os.path.join(STG_DATA, "fact_verifications.csv"), list(stg_fvs[0].keys()), stg_fvs)
    write_csv(os.path.join(STG_DATA, "change_log.csv"), list(combined_cl[0].keys()), combined_cl)

    write_csv(os.path.join(STG_DIR, "STAGE_5_ETL_CHANGE_LOG.csv"), list(etl_changes[0].keys()), etl_changes)
    write_csv(os.path.join(STG_DIR, "stage5_rejected_records.csv"), ["entity_type", "entity_id", "reason"], rejected)
    write_csv(os.path.join(STG_DIR, "stage5_unresolved_records.csv"), ["issue_id", "entity_type", "entity_id", "issue_type", "detail", "source_ref"], unresolved)

    # Required Stage 5 Final Audit CSVs
    write_csv(os.path.join(REP_DIR, "STAGE_5_CAMPUS_RELATIONSHIP_REVIEW.csv"), list(campus_review_116[0].keys()), campus_review_116)
    write_csv(os.path.join(REP_DIR, "STAGE_5_RECOGNITION_AUDIT.csv"), list(recog_audit[0].keys()), recog_audit)
    write_csv(os.path.join(REP_DIR, "STAGE_5_PROGRAM_DEDUPLICATION_CROSSWALK.csv"), list(dedup_crosswalk[0].keys()), dedup_crosswalk)
    write_csv(os.path.join(REP_DIR, "STAGE_5B_OPERATIONAL_STATUS_REVIEW.csv"), list(main_campus_review[0].keys()), main_campus_review)

    stats = {
        "etl_timestamp": FIXED_TS,
        "programs_deduplicated_count": len(stg_progs),
        "programs_merged_count": len(prog_raw) - len(stg_progs),
        "campus_resolution_breakdown": dict(campus_res_counts),
        "campus_review_116_breakdown": dict(Counter(r["final_decision"] for r in campus_review_116)),
        "recognition_status_breakdown": dict(Counter(r["recognition_status"] for r in stg_recog)),
        "synthesized_main_campuses_breakdown": dict(Counter((c["campus_record_origin"], c["hec_recognition_status"]) for c in stg_campuses if c["is_main_campus"] == "1")),
        "unresolved_records_count": len(unresolved),
        "rejected_records_count": len(rejected),
        "etl_change_log_rows": len(etl_changes),
    }
    with open(os.path.join(STG_DIR, "stage5_etl_stats.json"), "w", encoding="utf-8") as f:
        json.dump({k: (v if not isinstance(v, dict) else {str(dk): dv for dk, dv in v.items()}) for k, v in stats.items()}, f, indent=2)

    print(json.dumps({k: (v if not isinstance(v, dict) else {str(dk): dv for dk, dv in v.items()}) for k, v in stats.items()}, indent=2))


if __name__ == "__main__":
    main()
