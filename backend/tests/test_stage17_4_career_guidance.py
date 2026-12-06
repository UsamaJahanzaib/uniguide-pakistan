"""Stage 17.4 deterministic tests using isolated synthetic fixtures and read-only API isolation checks."""

import uuid
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.core.config import Settings, get_settings
from app.db.session import get_preview_engine, get_preview_session_factory
from app.main import create_app
from app.schemas.career_guidance import StudentGuidanceProfile
from app.services.eligibility_evaluator import (
    CandidateRecord,
    EligibilityEvaluator,
    EligibilityRuleRecord,
)
from app.services.recommendation_service import RecommendationService

REAL_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_test_6b"
PREVIEW_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_preview_dev"


def _uid(n: int) -> uuid.UUID:
    return uuid.UUID(f"00000000-0000-0000-0000-{n:012d}")


def _make_candidate(
    idx: int,
    *,
    name: str,
    sector: str = "public",
    province: str = "Punjab",
    city: str = "Lahore",
    program_title: str = "BS Computer Science",
    admission_status: str = "open",
) -> CandidateRecord:
    return CandidateRecord(
        institution_id=_uid(100 + idx),
        institution_name=name,
        institution_slug=name.lower().replace(" ", "-"),
        sector=sector,
        province_territory=province,
        city=city,
        program_id=_uid(200 + idx),
        program_title=program_title,
        normalized_title=program_title.lower(),
        discipline_broad="Computing",
        level="undergraduate",
        offering_id=_uid(300 + idx),
        campus_id=_uid(400 + idx),
        campus_name=f"{name} Main Campus",
        is_campus_unresolved=False,
        admission_status=admission_status,
    )


def _make_structured_rule(
    idx: int,
    *,
    min_hssc: float = 50.0,
    min_ssc: float | None = 60.0,
    allowed_groups: list[str] | None = None,
    req_subjects: list[str] | None = None,
    pre_med_allowed: bool = True,
    deficiency: str | None = "6 credit hours Math deficiency in 1st year",
    entry_test: str | None = "Institutional Test",
    entry_test_min: float | None = None,
) -> EligibilityRuleRecord:
    return EligibilityRuleRecord(
        rule_id=_uid(500 + idx),
        institution_id=_uid(100 + idx),
        offering_id=_uid(300 + idx),
        scope_type="offering_specific",
        academic_session="2026-27",
        applicant_qualification="HSSC / A-Level",
        minimum_marks_percent=min_hssc,
        minimum_grade=None,
        entry_test_name=entry_test,
        entry_test_minimum=entry_test_min,
        entry_test_weight_percent=40.0 if entry_test else None,
        official_wording="Synthetic test fixture rule.",
        structured_criteria={
            "required_qualifications": ["fsc_pre_eng", "fsc_pre_med", "ics", "a_level"],
            "allowed_subject_groups": allowed_groups or ["pre_engineering", "ics_math_physics", "a_level_stem"],
            "required_subjects": req_subjects if req_subjects is not None else ["Mathematics"],
            "min_hssc_percentage": min_hssc,
            "min_ssc_percentage": min_ssc,
            "pre_medical_allowed": pre_med_allowed,
            "deficiency_courses": deficiency,
            "ibcc_equivalence_required": True,
            "entry_test_required": entry_test is not None,
        },
        source_url="https://example.edu.pk/admissions",
    )


def _base_profile(**overrides) -> StudentGuidanceProfile:
    data = {
        "qualification": "fsc_pre_eng",
        "subject_group": "pre_engineering",
        "subjects": ["Mathematics", "Physics", "Chemistry"],
        "obtained_marks": 850,
        "total_marks": 1100,
        "ssc_obtained_marks": 900,
        "ssc_total_marks": 1100,
        "preferred_degree_query": "BS Computer Science",
        "preferred_sector": "both",
        "preferred_province": "Punjab",
        "preferred_city": "Lahore",
        "willing_to_relocate": True,
        "entry_test_taken": True,
        "entry_test_name": "Institutional Test",
        "entry_test_score_percent": 75.0,
    }
    data.update(overrides)
    return StudentGuidanceProfile(**data)


# 1. FSc Pre-Engineering applying for BS CS
def test_tc01_fsc_pre_eng_bs_cs_eligible():
    cand = _make_candidate(1, name="Alpha University")
    rule = _make_structured_rule(1)
    ev = EligibilityEvaluator().evaluate(_base_profile(), cand, [rule])
    assert ev.overall_status == "ELIGIBLE"
    assert ev.unmet_requirements == []
    assert ev.unknown_requirements == []


# 2. FSc Pre-Medical applying for BS CS
def test_tc02_fsc_pre_med_bs_cs_conditional_vs_excluded():
    prof = _base_profile(
        qualification="fsc_pre_med",
        subject_group="pre_medical",
        subjects=["Biology", "Physics", "Chemistry"],
    )
    cand_a = _make_candidate(1, name="Math Deficiency Univ")
    rule_a = _make_structured_rule(1, pre_med_allowed=True, deficiency="6 cr-hr Math deficiency")
    cand_b = _make_candidate(2, name="Strict Math Univ")
    rule_b = _make_structured_rule(2, pre_med_allowed=False, deficiency=None)

    res = RecommendationService().recommend(
        prof,
        [cand_a, cand_b],
        {cand_a.institution_id: [rule_a], cand_b.institution_id: [rule_b]},
    )
    assert len(res.recommendations) == 1
    assert res.recommendations[0].institution_name == "Math Deficiency Univ"
    assert res.recommendations[0].overall_status == "CONDITIONALLY_ELIGIBLE"
    assert len(res.excluded_candidates) == 1
    assert "Strict Math Univ" == res.excluded_candidates[0].institution_name


# 3. ICS student applying for BS AI
def test_tc03_ics_bs_ai_eligible():
    prof = _base_profile(
        qualification="ics",
        subject_group="ics_math_physics",
        subjects=["Mathematics", "Physics", "Computer Science"],
        preferred_degree_query="BS Artificial Intelligence",
    )
    cand = _make_candidate(1, name="AI Tech University", program_title="BS Artificial Intelligence")
    rule = _make_structured_rule(1)
    ev = EligibilityEvaluator().evaluate(prof, cand, [rule])
    assert ev.overall_status == "ELIGIBLE"


# 4. A-Level student with / without equivalence information
def test_tc04_alevel_ibcc_equivalence():
    cand = _make_candidate(1, name="Equiv Univ")
    rule = _make_structured_rule(1)

    prof_ok = _base_profile(
        qualification="a_level",
        subject_group="a_level_stem",
        subjects=["Mathematics", "Physics"],
        ibcc_equivalence_available=True,
    )
    assert EligibilityEvaluator().evaluate(prof_ok, cand, [rule]).overall_status == "ELIGIBLE"

    prof_pending = _base_profile(
        qualification="a_level",
        subject_group="a_level_stem",
        subjects=["Mathematics", "Physics"],
        ibcc_equivalence_available=None,
    )
    assert EligibilityEvaluator().evaluate(prof_pending, cand, [rule]).overall_status == "CONDITIONALLY_ELIGIBLE"

    prof_no = _base_profile(
        qualification="a_level",
        subject_group="a_level_stem",
        subjects=["Mathematics", "Physics"],
        ibcc_equivalence_available=False,
    )
    assert EligibilityEvaluator().evaluate(prof_no, cand, [rule]).overall_status == "INELIGIBLE"


# 5. Student below minimum marks
def test_tc05_below_minimum_marks_excluded():
    prof = _base_profile(obtained_marks=480, total_marks=1100)  # 43.64%
    cand = _make_candidate(1, name="Min 50 Univ")
    rule = _make_structured_rule(1, min_hssc=50.0)
    res = RecommendationService().recommend(prof, [cand], {cand.institution_id: [rule]})
    assert res.recommendations == []
    assert len(res.excluded_candidates) == 1
    assert "INELIGIBLE" in res.excluded_candidates[0].exclusion_reason


# 6. Student meeting marks but missing required subject
def test_tc06_missing_required_subject_ineligible():
    prof = _base_profile(
        qualification="fa",
        subject_group="humanities",
        subjects=["Economics", "Civics"],
    )
    cand = _make_candidate(1, name="Eng Univ")
    rule = _make_structured_rule(1, allowed_groups=["pre_engineering", "ics_math_physics"], pre_med_allowed=False, deficiency=None)
    ev = EligibilityEvaluator().evaluate(prof, cand, [rule])
    assert ev.overall_status == "INELIGIBLE"


# 7. Student meeting academic criteria but missing entry-test info
def test_tc07_missing_entry_test_conditional():
    prof = _base_profile(entry_test_taken=False, entry_test_score_percent=None)
    cand = _make_candidate(1, name="Test Univ")
    rule = _make_structured_rule(1, entry_test="NU Admission Test")
    ev = EligibilityEvaluator().evaluate(prof, cand, [rule])
    assert ev.overall_status == "CONDITIONALLY_ELIGIBLE"
    assert any("entry_test_requirement" in c for c in ev.conditional_requirements)


# 8. Student preferring public universities only
def test_tc08_public_sector_filter():
    prof = _base_profile(preferred_sector="public")
    pub = _make_candidate(1, name="Public Univ", sector="public")
    priv = _make_candidate(2, name="Private Univ", sector="private")
    rules = {pub.institution_id: [_make_structured_rule(1)], priv.institution_id: [_make_structured_rule(2)]}
    res = RecommendationService().recommend(prof, [pub, priv], rules)
    assert [r.institution_name for r in res.recommendations] == ["Public Univ"]
    assert [e.institution_name for e in res.excluded_candidates] == ["Private Univ"]


# 9. Student preferring a particular province (strict non-relocate)
def test_tc09_province_filter_no_relocate():
    prof = _base_profile(preferred_province="ICT", preferred_city="Islamabad", willing_to_relocate=False)
    ict = _make_candidate(1, name="ICT Univ", province="ICT", city="Islamabad")
    lhr = _make_candidate(2, name="Lahore Univ", province="Punjab", city="Lahore")
    rules = {ict.institution_id: [_make_structured_rule(1)], lhr.institution_id: [_make_structured_rule(2)]}
    res = RecommendationService().recommend(prof, [ict, lhr], rules)
    assert [r.institution_name for r in res.recommendations] == ["ICT Univ"]
    assert [e.institution_name for e in res.excluded_candidates] == ["Lahore Univ"]


# 10. Fewer than 3 supported universities -> never pads + deduplicates multiple campuses
def test_tc10_fewer_than_three_and_deduplicates_campuses():
    prof = _base_profile()
    c1_lhr = _make_candidate(1, name="MultiCampus Univ", city="Lahore")
    c1_isb = CandidateRecord(
        **{**c1_lhr.__dict__, "offering_id": _uid(901), "campus_id": _uid(902), "campus_name": "Islamabad Campus", "city": "Islamabad", "province_territory": "ICT"}
    )
    c2 = _make_candidate(2, name="Second Univ", city="Lahore")
    rules = {c1_lhr.institution_id: [_make_structured_rule(1)], c2.institution_id: [_make_structured_rule(2)]}
    res = RecommendationService().recommend(prof, [c1_lhr, c1_isb, c2], rules)
    assert len(res.recommendations) == 2
    assert res.insufficient_data_notice is not None
    multi = next(r for r in res.recommendations if r.institution_name == "MultiCampus Univ")
    assert multi.alternative_campuses == ["Islamabad Campus"]


# 11. Unverified rules -> UNKNOWN never becomes ELIGIBLE
def test_tc11_unknown_never_eligible():
    prof = _base_profile()
    cand = _make_candidate(1, name="Unstructured Univ")
    unstructured_rule = EligibilityRuleRecord(
        rule_id=_uid(501),
        institution_id=cand.institution_id,
        offering_id=None,
        scope_type="institution_or_level_wide",
        academic_session="2026-27",
        applicant_qualification="HSSC",
        minimum_marks_percent=50.0,
        minimum_grade=None,
        entry_test_name=None,
        entry_test_minimum=None,
        entry_test_weight_percent=None,
        official_wording="Min 50% HSSC.",
        structured_criteria=None,
        source_url="https://example.edu.pk",
    )
    ev = EligibilityEvaluator().evaluate(prof, cand, [unstructured_rule])
    assert ev.overall_status == "INSUFFICIENT_INFORMATION"
    assert ev.overall_status != "ELIGIBLE"
    assert len(ev.unknown_requirements) >= 1

    # Zero rules case
    ev_none = EligibilityEvaluator().evaluate(prof, cand, [])
    assert ev_none.overall_status == "INSUFFICIENT_INFORMATION"


# 12. Invalid marks or incomplete profile rejected server-side
def test_tc12_invalid_marks_rejected():
    with pytest.raises(ValidationError):
        _base_profile(obtained_marks=1200, total_marks=1100)
    with pytest.raises(ValidationError):
        _base_profile(ssc_obtained_marks=900, ssc_total_marks=None)
    with pytest.raises(ValidationError):
        _base_profile(preferred_degree_query=" ")


# API integration: /public vs /preview isolation and governance labels
def test_api_career_guidance_public_vs_preview_isolation(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DATABASE_URL", REAL_DB_URL)
    monkeypatch.setenv("ENABLE_PREVIEW_MODE", "true")
    monkeypatch.setenv("PREVIEW_DATABASE_URL", PREVIEW_DB_URL)
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    get_settings.cache_clear()
    get_preview_engine.cache_clear()
    get_preview_session_factory.cache_clear()

    app = create_app(get_settings())
    client = TestClient(app)

    # 1. Qualifications taxonomy
    q_resp = client.get("/api/v1/public/career-guidance/qualifications")
    assert q_resp.status_code == 200
    assert len(q_resp.json()["qualifications"]) == 10

    # 2. Invalid marks returns 422
    bad = client.post(
        "/api/v1/public/career-guidance/profile/validate",
        json={
            "qualification": "fsc_pre_eng",
            "subject_group": "pre_engineering",
            "obtained_marks": 1150,
            "total_marks": 1100,
            "preferred_degree_query": "Computer Science",
        },
    )
    assert bad.status_code == 422

    # 3. Production /public/career-guidance/recommendations returns 0 draft records
    payload = {
        "qualification": "fsc_pre_eng",
        "subject_group": "pre_engineering",
        "subjects": ["Mathematics", "Physics", "Chemistry"],
        "obtained_marks": 880,
        "total_marks": 1100,
        "ssc_obtained_marks": 920,
        "ssc_total_marks": 1100,
        "preferred_degree_query": "Computer Science",
        "preferred_sector": "both",
        "willing_to_relocate": True,
    }
    pub_rec = client.post("/api/v1/public/career-guidance/recommendations", json=payload)
    assert pub_rec.status_code == 200
    pub_body = pub_rec.json()
    assert pub_body["data_visibility_scope"] == "published"
    assert pub_body["is_preview_data"] is False
    assert pub_body["total_candidates_evaluated"] == 0
    assert pub_body["recommendations"] == []

    # 4. Preview /preview/career-guidance/recommendations evaluates preview_* views & labels preview visibly
    prev_rec = client.post("/api/v1/preview/career-guidance/recommendations", json=payload)
    assert prev_rec.status_code == 200
    prev_body = prev_rec.json()
    assert prev_body["data_visibility_scope"] == "preview"
    assert prev_body["is_preview_data"] is True
    assert "PREVIEW" in prev_body["governance_notice"]
    assert prev_body["total_candidates_evaluated"] > 0
    assert len(prev_body["recommendations"]) <= 3
    # Since structured_criteria is NULL in uniguide_preview_dev, no candidate may be marked ELIGIBLE
    for rec in prev_body["recommendations"]:
        assert rec["overall_status"] != "ELIGIBLE"
        assert rec["rule_metadata"]["structured_criteria_populated"] is False
