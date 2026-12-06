"""Stage 17.4.3 mandatory regression tests for canonical program & strict campus geographic matching."""

import uuid
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.db.session import get_preview_engine, get_preview_session_factory
from app.main import create_app
from app.schemas.career_guidance import StudentGuidanceProfile
from app.services.eligibility_evaluator import CandidateRecord, EligibilityRuleRecord
from app.services.program_matcher import match_program_title
from app.services.recommendation_service import RecommendationService

REAL_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_test_6b"
PREVIEW_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_preview_dev"


def _uid(n: int) -> uuid.UUID:
    return uuid.UUID(f"00000000-0000-0000-0000-{n:012d}")


def _cand(
    idx: int,
    *,
    inst_id: int | None = None,
    name: str,
    title: str,
    campus_name: str = "Main Campus Islamabad",
    city: str | None = "Islamabad",
    province: str = "ICT",
    sector: str = "public",
    campus_id: uuid.UUID | None = None,
    offering_id: uuid.UUID | None = None,
    is_campus_unresolved: bool = False,
) -> CandidateRecord:
    iid = _uid(100 + (inst_id if inst_id is not None else idx))
    return CandidateRecord(
        institution_id=iid,
        institution_name=name,
        institution_slug=name.lower().replace(" ", "-"),
        sector=sector,
        province_territory=province,
        city=city,
        program_id=_uid(200 + idx),
        program_title=title,
        normalized_title=title.lower(),
        discipline_broad="Computing",
        level="undergraduate",
        offering_id=offering_id if offering_id is not None else _uid(300 + idx),
        campus_id=campus_id if campus_id is not None else (None if is_campus_unresolved else _uid(400 + idx)),
        campus_name=campus_name,
        is_campus_unresolved=is_campus_unresolved,
        admission_status="open",
    )


def _rule(inst_idx: int, *, min_hssc: float = 50.0, structured: bool = True) -> EligibilityRuleRecord:
    return EligibilityRuleRecord(
        rule_id=_uid(500 + inst_idx),
        institution_id=_uid(100 + inst_idx),
        offering_id=None,
        scope_type="institution_or_level_wide",
        academic_session="2026-27",
        applicant_qualification="HSSC",
        minimum_marks_percent=min_hssc,
        minimum_grade=None,
        entry_test_name="Entry Test",
        entry_test_minimum=None,
        entry_test_weight_percent=40.0,
        official_wording="Fixture rule.",
        structured_criteria={
            "required_qualifications": ["fsc_pre_eng", "ics"],
            "allowed_subject_groups": ["pre_engineering", "ics_math_physics"],
            "required_subjects": ["Mathematics"],
            "min_hssc_percentage": min_hssc,
            "min_ssc_percentage": 60.0,
            "pre_medical_allowed": False,
        }
        if structured
        else None,
        source_url="https://example.edu.pk",
    )


def _profile(**overrides) -> StudentGuidanceProfile:
    data = {
        "qualification": "fsc_pre_eng",
        "subject_group": "pre_engineering",
        "subjects": ["Mathematics", "Physics", "Chemistry"],
        "obtained_marks": 880,
        "total_marks": 1100,
        "ssc_obtained_marks": 900,
        "ssc_total_marks": 1100,
        "preferred_degree_query": "Bachelor of Software Engineering",
        "preferred_sector": "both",
        "preferred_province": "ICT",
        "preferred_city": "Islamabad",
        "willing_to_relocate": False,
        "entry_test_taken": True,
        "entry_test_name": "Entry Test",
        "entry_test_score_percent": 80.0,
    }
    data.update(overrides)
    return StudentGuidanceProfile(**data)


# 1. Bachelor of Software Engineering + ICT Islamabad: Psychology excluded
def test_01_se_ict_excludes_psychology():
    se = _cand(1, name="SE Univ", title="BS Software Engineering")
    psy = _cand(2, name="Psy Univ", title="Bachelor of Science in Psychology")
    res = RecommendationService().recommend(_profile(), [se, psy], {se.institution_id: [_rule(1)], psy.institution_id: [_rule(2)]})
    assert [r.institution_name for r in res.recommendations] == ["SE Univ"]
    assert any(e.institution_name == "Psy Univ" for e in res.excluded_candidates)


# 2. Bachelor of Software Engineering + ICT Islamabad: COMSATS Abbottabad excluded
def test_02_se_ict_excludes_comsats_abbottabad():
    abb = _cand(1, inst_id=10, name="COMSATS", title="BS Software Engineering", campus_name="Abbottabad", city="Abbottabad", province="Khyber_Pakhtunkhwa")
    isb = _cand(2, inst_id=10, name="COMSATS", title="BS Software Engineering", campus_name="Islamabad Main Campus", city="Islamabad", province="ICT")
    res = RecommendationService().recommend(_profile(), [abb, isb], {_uid(110): [_rule(10)]})
    assert len(res.recommendations) == 1
    assert res.recommendations[0].campus_name == "Islamabad Main Campus"
    assert res.recommendations[0].alternative_campuses == []


# 3. Only verified SE offerings at matching campuses appear
def test_03_only_verified_se_at_matching_campuses():
    se_isb = _cand(1, name="Air University", title="Bachelor of Software Engineering (PEC)")
    cs_isb = _cand(2, name="CS Univ", title="BS Computer Science")
    se_lhr = _cand(3, name="Lahore Univ", title="BS Software Engineering", campus_name="Lahore", city="Lahore", province="Punjab")
    res = RecommendationService().recommend(
        _profile(),
        [se_isb, cs_isb, se_lhr],
        {se_isb.institution_id: [_rule(1)], cs_isb.institution_id: [_rule(2)], se_lhr.institution_id: [_rule(3)]},
    )
    assert [r.institution_name for r in res.recommendations] == ["Air University"]


# 4. BS Computer Science must not automatically match BS Software Engineering
def test_04_cs_does_not_match_se():
    m = match_program_title(query="Bachelor of Software Engineering", program_title="BS Computer Science", program_level="undergraduate")
    assert m.matched is False


# 5. Software Engineering must not match Psychology
def test_05_se_does_not_match_psychology():
    m = match_program_title(query="Software Engineering", program_title="Bachelor of Psychology", program_level="undergraduate")
    assert m.matched is False


# 6. Islamabad campus must not be confused with Abbottabad campus
def test_06_islamabad_not_confused_with_abbottabad():
    abb = _cand(1, name="COMSATS", title="BS Software Engineering", campus_name="Abbottabad", city="Abbottabad", province="Khyber_Pakhtunkhwa")
    res = RecommendationService().recommend(_profile(), [abb], {abb.institution_id: [_rule(1)]})
    assert res.recommendations == []


# 7. Institution headquarters must not be used as campus location
def test_07_hq_not_used_as_campus_location():
    # Campus has Punjab/Lahore even if HQ were ICT -> campus location governs
    branch = _cand(1, name="HQ-ICT Univ", title="BS Software Engineering", campus_name="Lahore Branch", city="Lahore", province="Punjab")
    res = RecommendationService().recommend(_profile(), [branch], {branch.institution_id: [_rule(1)]})
    assert res.recommendations == []


# 8. Unknown campus city must not satisfy an Islamabad filter
def test_08_unknown_campus_city_excluded():
    unknown_city = _cand(1, name="Unresolved Univ", title="BS Software Engineering", city=None, province="ICT", is_campus_unresolved=True)
    res = RecommendationService().recommend(_profile(), [unknown_city], {unknown_city.institution_id: [_rule(1)]})
    assert res.recommendations == []
    assert any("missing" in e.exclusion_reason.lower() or "unresolved" in e.exclusion_reason.lower() for e in res.excluded_candidates)


# 9. No matching program must return zero recommendations
def test_09_no_matching_program_returns_zero():
    psy = _cand(1, name="Psy Univ", title="BS Psychology")
    res = RecommendationService().recommend(_profile(preferred_degree_query="Bachelor of"), [psy], {psy.institution_id: [_rule(1)]})
    assert res.recommendations == []


# 10. No matching campus must return zero recommendations
def test_10_no_matching_campus_returns_zero():
    se_kchi = _cand(1, name="Karachi Univ", title="BS Software Engineering", campus_name="Karachi", city="Karachi", province="Sindh")
    res = RecommendationService().recommend(_profile(), [se_kchi], {se_kchi.institution_id: [_rule(1)]})
    assert res.recommendations == []


# 11. One valid candidate must return one recommendation, not three
def test_11_one_valid_returns_one():
    c1 = _cand(1, name="Univ One", title="BS Software Engineering")
    res = RecommendationService().recommend(_profile(), [c1], {c1.institution_id: [_rule(1)]})
    assert len(res.recommendations) == 1


# 12. Two valid candidates must return two recommendations
def test_12_two_valid_returns_two():
    c1 = _cand(1, name="Univ One", title="BS Software Engineering")
    c2 = _cand(2, name="Univ Two", title="BE Software Engineering")
    res = RecommendationService().recommend(_profile(), [c1, c2], {c1.institution_id: [_rule(1)], c2.institution_id: [_rule(2)]})
    assert len(res.recommendations) == 2


# 13. Three valid candidates must return three recommendations
def test_13_three_valid_returns_three():
    cands = [_cand(i, name=f"Univ {i}", title="BS Software Engineering") for i in range(1, 5)]
    rules = {c.institution_id: [_rule(i)] for i, c in enumerate(cands, 1)}
    res = RecommendationService().recommend(_profile(), cands, rules)
    assert len(res.recommendations) == 3


# 14. Ineligible candidates must never appear as eligible
def test_14_ineligible_never_eligible():
    c1 = _cand(1, name="High Min Univ", title="BS Software Engineering")
    res = RecommendationService().recommend(_profile(obtained_marks=500, total_marks=1100), [c1], {c1.institution_id: [_rule(1, min_hssc=60.0)]})
    assert res.recommendations == []
    assert "INELIGIBLE" in res.excluded_candidates[0].exclusion_reason


# 15. Unverified program records must not be presented as verified offerings
def test_15_unverified_not_presented_as_eligible():
    c1 = _cand(1, name="Unstructured Univ", title="BS Software Engineering")
    res = RecommendationService().recommend(_profile(), [c1], {c1.institution_id: [_rule(1, structured=False)]})
    assert len(res.recommendations) == 1
    assert res.recommendations[0].overall_status == "INSUFFICIENT_INFORMATION"
    assert res.recommendations[0].rule_metadata.structured_criteria_populated is False


# 16. Public and preview data must remain isolated
def test_16_public_and_preview_isolated(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DATABASE_URL", REAL_DB_URL)
    monkeypatch.setenv("ENABLE_PREVIEW_MODE", "true")
    monkeypatch.setenv("PREVIEW_DATABASE_URL", PREVIEW_DB_URL)
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    get_settings.cache_clear()
    get_preview_engine.cache_clear()
    get_preview_session_factory.cache_clear()

    client = TestClient(create_app(get_settings()))
    payload = {
        "qualification": "fsc_pre_eng",
        "subject_group": "pre_engineering",
        "subjects": ["Mathematics", "Physics", "Chemistry"],
        "obtained_marks": 880,
        "total_marks": 1100,
        "preferred_degree_query": "Bachelor of Software Engineering",
        "preferred_province": "ICT",
        "preferred_city": "Islamabad",
        "willing_to_relocate": False,
    }
    pub = client.post("/api/v1/public/career-guidance/recommendations", json=payload)
    assert pub.status_code == 200
    assert pub.json()["data_visibility_scope"] == "published"
    assert pub.json()["recommendations"] == []

    prev = client.post("/api/v1/preview/career-guidance/recommendations", json=payload)
    assert prev.status_code == 200
    prev_body = prev.json()
    assert prev_body["data_visibility_scope"] == "preview"
    assert prev_body["is_preview_data"] is True
    for r in prev_body["recommendations"]:
        assert "software engineering" in r["program_title"].lower()
        assert r["city"] == "Islamabad"
        assert r["province_territory"] == "ICT"
