"""Automated tests for all Stage 6C Public Read APIs, provenance, caveats, and uniguide_public_ro."""

from datetime import date, datetime, timedelta, timezone
import uuid

from app.core.security import hash_password
from app.models.academics import (
    AdmissionCycle,
    EligibilityRule,
    FeeComponent,
    FeeSchedule,
    Program,
    ProgramOffering,
    Scholarship,
)
from app.models.auth import User
from app.models.institutions import Campus, Institution
from app.models.regulatory import AccreditationBody, ProgramAccreditation


def test_public_apis_end_to_end_and_safety_gates(client, db_session):
    sub = User(user_id=uuid.uuid4(), email=f"pub-sub-{uuid.uuid4().hex[:6]}@u.pk", password_hash=hash_password("x"), role="researcher")
    rev = User(user_id=uuid.uuid4(), email=f"pub-rev-{uuid.uuid4().hex[:6]}@u.pk", password_hash=hash_password("x"), role="reviewer")
    db_session.add_all([sub, rev])
    db_session.flush()

    now_ts = datetime.now(timezone.utc)
    today = date.today()
    tag = uuid.uuid4().hex[:6]

    # Published active university (classification_pending) + draft university + suspended university
    u_pub = Institution(
        record_id=uuid.uuid4(), canonical_name=f"Alpha Tech {tag}", official_name_as_published=f"Alpha Tech {tag}",
        slug=f"alpha-tech-{tag}", sector="public", institution_type="classification_pending",
        province_territory="ICT", city="Islamabad", operational_status="active", verification_status="official_listed",
        detail_source_url="https://hec.gov.pk/alpha", retrieved_at=now_ts,
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    u_draft = Institution(
        record_id=uuid.uuid4(), canonical_name=f"Draft Uni {tag}", official_name_as_published=f"Draft Uni {tag}",
        slug=f"draft-uni-{tag}", sector="public", institution_type="university",
        province_territory="Punjab", city="Lahore", operational_status="active", verification_status="official_listed",
        publication_state="draft",
    )
    u_susp = Institution(
        record_id=uuid.uuid4(), canonical_name=f"Susp Uni {tag}", official_name_as_published=f"Susp Uni {tag}",
        slug=f"susp-uni-{tag}", sector="private", institution_type="university",
        province_territory="Sindh", city="Karachi", operational_status="suspended", verification_status="needs_review",
        publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    db_session.add_all([u_pub, u_draft, u_susp])
    db_session.flush()

    # Recognized sub-campus + study_center (must be excluded)
    c_rec = Campus(
        record_id=uuid.uuid4(), parent_institution_id=u_pub.record_id,
        official_name=f"Alpha Tech Lahore {tag}", normalized_name=f"Lahore {tag}",
        campus_type="sub_campus", campus_record_origin="stage1_hec_directory",
        province_territory="Punjab", city="Lahore", hec_recognition_status="recognized", operational_status="active",
        is_main_campus=False, publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    c_sc = Campus(
        record_id=uuid.uuid4(), parent_institution_id=u_pub.record_id,
        official_name=f"Alpha Study Center {tag}", normalized_name=f"SC {tag}",
        campus_type="study_center", campus_record_origin="stage1_hec_directory",
        province_territory="Punjab", city="Multan", hec_recognition_status="not_applicable", operational_status="active",
        is_main_campus=False, publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    db_session.add_all([c_rec, c_sc])
    db_session.flush()

    # Programs & Offerings (1 resolved campus, 1 unresolved campus_id=None)
    p1 = Program(
        program_id=uuid.uuid4(), institution_id=u_pub.record_id, official_title=f"BS Robotics {tag}",
        normalized_title=f"bs robotics {tag}", level="undergraduate", mode="on_campus",
        official_program_url="https://alpha.edu.pk/bs-robotics", retrieved_at=now_ts,
        verification_status="official_listed", publication_state="published",
        submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    p2_no_elig = Program(
        program_id=uuid.uuid4(), institution_id=u_pub.record_id, official_title=f"BS Ethics {tag}",
        normalized_title=f"bs ethics {tag}", level="undergraduate", mode="on_campus",
        verification_status="official_listed", publication_state="published",
        submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    db_session.add_all([p1, p2_no_elig])
    db_session.flush()

    o1 = ProgramOffering(
        offering_id=uuid.uuid4(), program_id=p1.program_id, campus_id=c_rec.record_id, institution_id=u_pub.record_id,
        raw_campus_name=f"Lahore {tag}", campus_resolution_status="verified_stage1_sub_campus", mode="on_campus",
        official_url="https://alpha.edu.pk/lahore/robotics", retrieved_at=now_ts,
        verification_status="official_listed", publication_state="published",
        submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    o2 = ProgramOffering(
        offering_id=uuid.uuid4(), program_id=p1.program_id, campus_id=None, institution_id=u_pub.record_id,
        raw_campus_name="Unverified Subsite", campus_resolution_status="unresolved_campus", mode="on_campus",
        verification_status="official_listed", publication_state="published",
        submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    db_session.add_all([o1, o2])
    db_session.flush()

    # Offering-specific eligibility for p1 (p2 has none -> returns unverified)
    db_session.add(
        EligibilityRule(
            rule_id=uuid.uuid4(), institution_id=u_pub.record_id, offering_id=o1.offering_id,
            scope_type="offering_specific", official_wording="HSSC Pre-Engg >= 60%",
            source_url="https://alpha.edu.pk/elig", retrieved_at=now_ts, verification_status="official_listed",
            publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
        )
    )

    # Admissions: 1 current, 1 stale open
    db_session.add_all([
        AdmissionCycle(
            cycle_id=uuid.uuid4(), institution_id=u_pub.record_id, cycle_name=f"Open {tag}",
            application_deadline_date=today + timedelta(days=10), admission_status="open",
            source_url="https://alpha.edu.pk/adm", retrieved_at=now_ts,
            publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
        ),
        AdmissionCycle(
            cycle_id=uuid.uuid4(), institution_id=u_pub.record_id, cycle_name=f"Stale {tag}",
            application_deadline_date=today - timedelta(days=10), admission_status="open",
            source_url="https://alpha.edu.pk/adm-old", retrieved_at=now_ts,
            publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
        ),
    ])

    # Fees: 1 current + component, 1 historical
    f_cur = FeeSchedule(
        schedule_id=uuid.uuid4(), institution_id=u_pub.record_id, academic_session="2026-2027",
        session_start_year=2026, session_end_year=2027, is_session_dated=True, currency="PKR",
        billing_basis="per_semester", source_url="https://alpha.edu.pk/fees", retrieved_at=now_ts,
        verification_status="official_listed", publication_state="published",
        submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    f_old = FeeSchedule(
        schedule_id=uuid.uuid4(), institution_id=u_pub.record_id, academic_session="2022-2023",
        session_start_year=2022, session_end_year=2023, is_session_dated=True, currency="PKR",
        billing_basis="per_semester", source_url="https://alpha.edu.pk/fees-old", retrieved_at=now_ts,
        verification_status="official_listed", publication_state="published",
        submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
    )
    db_session.add_all([f_cur, f_old])
    db_session.flush()
    db_session.add(FeeComponent(component_id=uuid.uuid4(), schedule_id=f_cur.schedule_id, component_type="tuition", amount=80000, currency="PKR"))

    # Scholarship
    db_session.add(
        Scholarship(
            scholarship_id=uuid.uuid4(), institution_id=u_pub.record_id, name=f"Merit {tag}",
            scholarship_type="merit", source_url="https://alpha.edu.pk/sch", retrieved_at=now_ts,
            publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
        )
    )

    # Accreditation: 1 listed_non_accredited + 1 fake_unrecognized (excluded)
    body = AccreditationBody(record_id=uuid.uuid4(), authority_code=f"AHPC-{tag}", name="AHPC", acronym="AHPC")
    db_session.add(body)
    db_session.flush()
    db_session.add_all([
        ProgramAccreditation(
            record_id=uuid.uuid4(), accreditation_body_id=body.record_id, authority_acronym="AHPC",
            matched_institution_id=u_pub.record_id, program_title=f"BS Robotics {tag}",
            status_normalized="compliant_listed", verification_status="official_listed",
            source_url="https://ahpc.org.pk/list", retrieved_at=now_ts,
            publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
        ),
        ProgramAccreditation(
            record_id=uuid.uuid4(), accreditation_body_id=body.record_id, authority_acronym="PNMC",
            matched_institution_id=u_pub.record_id, program_title=f"Fake {tag}",
            status_normalized="fake_unrecognized", verification_status="needs_review",
            publication_state="published", submitted_by=sub.user_id, approved_by=rev.user_id, approved_at=now_ts,
        ),
    ])
    db_session.commit()

    # 1. Universities search, pagination, and exclusions
    r_unis = client.get("/api/v1/public/universities", params={"q": tag})
    assert r_unis.status_code == 200
    assert r_unis.json()["total"] == 1
    u_item = r_unis.json()["items"][0]
    assert u_item["slug"] == u_pub.slug
    assert u_item["has_classification_caveat"] is True
    assert u_item["provenance"]["source_url"] == "https://hec.gov.pk/alpha"
    assert client.get(f"/api/v1/public/universities/{u_draft.slug}").status_code == 404
    assert client.get(f"/api/v1/public/universities/{u_susp.slug}").status_code == 404

    # 2. Campuses (study_center excluded)
    r_camps = client.get(f"/api/v1/public/universities/{u_pub.slug}/campuses")
    assert r_camps.status_code == 200
    assert len(r_camps.json()) == 1
    assert r_camps.json()[0]["campus_id"] == str(c_rec.record_id)
    assert client.get(f"/api/v1/public/campuses/{c_rec.record_id}").status_code == 200

    # 3. Programs, offerings (unresolved campus preserved), eligibility
    r_progs = client.get("/api/v1/public/programs", params={"q": tag})
    assert r_progs.status_code == 200
    assert r_progs.json()["total"] == 2
    r_pdet = client.get(f"/api/v1/public/programs/{p1.program_id}")
    assert r_pdet.status_code == 200
    assert len(r_pdet.json()["offerings"]) == 2
    assert any(o["is_campus_unresolved"] and o["campus_id"] is None for o in r_pdet.json()["offerings"])
    assert client.get(f"/api/v1/public/offerings", params={"institution_id": str(u_pub.record_id)}).json()["total"] == 2

    r_el1 = client.get(f"/api/v1/public/programs/{p1.program_id}/eligibility")
    assert r_el1.json()["eligibility_status"] == "verified"
    r_el2 = client.get(f"/api/v1/public/programs/{p2_no_elig.program_id}/eligibility")
    assert r_el2.json()["eligibility_status"] == "unverified"

    # 4. Admissions current vs historical
    r_adm_cur = client.get("/api/v1/public/admissions", params={"scope": "current", "institution_id": str(u_pub.record_id)})
    assert r_adm_cur.json()["total"] == 1
    r_adm_hist = client.get("/api/v1/public/admissions", params={"scope": "historical", "institution_id": str(u_pub.record_id)})
    assert r_adm_hist.json()["total"] == 1
    assert r_adm_hist.json()["items"][0]["effective_admission_state"] == "stale_open_claim"

    # 5. Fees current vs historical
    r_fee_cur = client.get("/api/v1/public/fees", params={"scope": "current", "institution_id": str(u_pub.record_id)})
    assert r_fee_cur.json()["total"] == 1
    assert r_fee_cur.json()["items"][0]["components"][0]["amount"] == 80000.0
    r_fee_hist = client.get("/api/v1/public/fees", params={"scope": "historical", "institution_id": str(u_pub.record_id)})
    assert r_fee_hist.json()["total"] == 1

    # 6. Scholarships & Accreditations
    r_sch = client.get("/api/v1/public/scholarships", params={"institution_id": str(u_pub.record_id)})
    assert r_sch.json()["total"] == 1
    assert r_sch.json()["items"][0]["requires_portal_deadline_verification"] is True

    r_acc = client.get("/api/v1/public/accreditations", params={"institution_id": str(u_pub.record_id)})
    assert r_acc.json()["total"] == 1
    assert r_acc.json()["items"][0]["publication_accreditation_tier"] == "listed_non_accredited"

    # 7. Comparison endpoint with caveats & provenance
    r_cmp = client.post("/api/v1/public/compare", json={"institution_ids": [str(u_pub.record_id)], "program_ids": [str(p1.program_id)]})
    assert r_cmp.status_code == 200
    assert any(c["code"] == "CLASSIFICATION_PENDING" for c in r_cmp.json()["institutions"][0]["caveats"])
    assert any(c["code"] == "UNRESOLVED_CAMPUS" for c in r_cmp.json()["programs"][0]["caveats"])
