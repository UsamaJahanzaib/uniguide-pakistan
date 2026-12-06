"""Stage 17.6 Evaluator safety & reconciliation regression tests (isolated synthetic fixtures)."""

import uuid
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.db.session import get_preview_engine, get_preview_session_factory
from app.main import create_app
from app.schemas.career_guidance import StudentGuidanceProfile
from app.services.eligibility_evaluator import CandidateRecord, EligibilityEvaluator, EligibilityRuleRecord
from app.services.recommendation_service import RecommendationService

REAL_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_test_6b"
PREVIEW_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_preview_dev"


def _uid(n: int) -> uuid.UUID:
    return uuid.UUID(f"00000000-0000-0000-0000-{n:012d}")


def _cand(level: str = "undergraduate", admission_status: str | None = "open") -> CandidateRecord:
    return CandidateRecord(
        institution_id=_uid(1),
        institution_name="Pilot University",
        institution_slug="pilot-university",
        sector="public",
        province_territory="ICT",
        city="Islamabad",
        program_id=_uid(2),
        program_title="BS Computer Science",
        normalized_title="bs computer science",
        discipline_broad="Computing",
        level=level,
        offering_id=_uid(3),
        campus_id=_uid(4),
        campus_name="Main Campus Islamabad",
        is_campus_unresolved=False,
        admission_status=admission_status,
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
        "preferred_degree_query": "BS Computer Science",
        "preferred_province": "ICT",
        "preferred_city": "Islamabad",
        "willing_to_relocate": False,
        "entry_test_taken": True,
        "entry_test_name": "Entry Test",
        "entry_test_score_percent": 75.0,
    }
    data.update(overrides)
    return StudentGuidanceProfile(**data)


def _rule(
    idx: int = 1,
    *,
    offering_id: uuid.UUID | None = None,
    scope: str = "institution_or_level_wide",
    session: str | None = "2026-27",
    qual: str = "HSSC / FSc",
    min_pct: float | None = 50.0,
    grade: str | None = None,
    test_name: str | None = "Entry Test",
    wording: str = "Min 50% HSSC.",
    structured: dict | None = None,
    source_url: str | None = "https://example.edu.pk/admissions",
) -> EligibilityRuleRecord:
    return EligibilityRuleRecord(
        rule_id=_uid(500 + idx),
        institution_id=_uid(1),
        offering_id=offering_id,
        scope_type=scope,
        academic_session=session,
        applicant_qualification=qual,
        minimum_marks_percent=min_pct,
        minimum_grade=grade,
        entry_test_name=test_name,
        entry_test_minimum=None,
        entry_test_weight_percent=50.0 if test_name else None,
        official_wording=wording,
        structured_criteria=structured,
        source_url=source_url,
    )


FULL_SC = {
    "required_qualifications": ["fsc_pre_eng", "ics"],
    "allowed_subject_groups": ["pre_engineering", "ics_math_physics"],
    "required_subjects": ["Mathematics"],
    "min_hssc_percentage": 50.0,
    "min_ssc_percentage": 60.0,
}


def test_17_6_program_specific_vs_institution_wide():
    r_inst = _rule(1, scope="institution_or_level_wide", min_pct=50.0, structured=FULL_SC)
    r_off = _rule(2, offering_id=_uid(3), scope="offering_specific", min_pct=60.0, structured={**FULL_SC, "min_hssc_percentage": 60.0})
    ev = EligibilityEvaluator().evaluate(_profile(obtained_marks=580, total_marks=1100), _cand(), [r_inst, r_off])
    assert ev.overall_status == "INELIGIBLE"
    assert ev.rule_metadata.rule_id == _uid(502)


def test_17_6_graduate_only_rule_excluded_from_undergraduate():
    grad_mphil = _rule(1, qual="16 years education (BS/MSc)", min_pct=None, grade="2.50/4.00 CGPA", test_name="NTS GAT-General (>=50%)", wording="MPhil >= 2.50 CGPA + GAT >= 50%.")
    grad_phd = _rule(2, qual="18 years education (MPhil/MS)", min_pct=None, grade="3.00/4.00 CGPA", test_name="QAU PhD Test / GAT-Subject", wording="PhD >= 3.00 CGPA + GAT-Subject.")
    ev = EligibilityEvaluator().evaluate(_profile(), _cand("undergraduate"), [grad_mphil, grad_phd])
    assert ev.overall_status == "INSUFFICIENT_INFORMATION"
    assert ev.rule_metadata.rule_id is None
    assert any(c.code == "GRADUATE_RULES_EXCLUDED" for c in ev.caveats)


def test_17_6_graduate_rule_skipped_in_favor_of_ug_rule():
    grad_mphil = _rule(1, qual="16 years education (BS/MSc)", min_pct=None, test_name="NTS GAT-General", wording="MPhil GAT.")
    ug_bs = _rule(2, qual="HSSC / FSc", min_pct=50.0, test_name="USAT waived for Fall 2026", wording="Min 50% HSSC.", structured=FULL_SC)
    ev = EligibilityEvaluator().evaluate(_profile(), _cand("undergraduate"), [grad_mphil, ug_bs])
    assert ev.rule_metadata.rule_id == _uid(502)
    assert "GAT" not in (ev.rule_metadata.official_wording or "")


def test_17_6_ambiguous_multi_rule_and_conflicting_rules():
    r1 = _rule(1, scope="institution_or_level_wide", min_pct=50.0, structured=FULL_SC)
    r2 = _rule(2, scope="institution_or_level_wide", min_pct=60.0, structured=FULL_SC)
    ev = EligibilityEvaluator().evaluate(_profile(), _cand(), [r1, r2])
    assert ev.overall_status == "CONDITIONALLY_ELIGIBLE"
    assert any(c.code == "MULTIPLE_LEVEL_WIDE_RULES" for c in ev.caveats)


def test_17_6_null_structured_criteria_never_satisfied():
    ev = EligibilityEvaluator().evaluate(_profile(), _cand(), [_rule(1, structured=None)])
    assert ev.overall_status == "INSUFFICIENT_INFORMATION"
    assert ev.overall_status != "ELIGIBLE"


def test_17_6_missing_source_historical_stale_conditional_and_missing_subject():
    assert EligibilityEvaluator().evaluate(_profile(), _cand(), [_rule(1, source_url=None, structured=FULL_SC)]).overall_status == "INSUFFICIENT_INFORMATION"
    assert EligibilityEvaluator().evaluate(_profile(), _cand(), [_rule(1, session="2023-24", structured=FULL_SC)]).overall_status == "CONDITIONALLY_ELIGIBLE"
    assert EligibilityEvaluator().evaluate(_profile(), _cand(admission_status="stale_open_claim"), [_rule(1, structured=FULL_SC)]).overall_status == "CONDITIONALLY_ELIGIBLE"
    assert EligibilityEvaluator().evaluate(_profile(entry_test_taken=False), _cand(), [_rule(1, structured=FULL_SC)]).overall_status == "CONDITIONALLY_ELIGIBLE"
    assert EligibilityEvaluator().evaluate(_profile(qualification="fa", subject_group="humanities", subjects=["History"]), _cand(), [_rule(1, structured=FULL_SC)]).overall_status == "INELIGIBLE"


def test_17_6_api_live_air_university_no_gat_wording(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DATABASE_URL", REAL_DB_URL)
    monkeypatch.setenv("ENABLE_PREVIEW_MODE", "true")
    monkeypatch.setenv("PREVIEW_DATABASE_URL", PREVIEW_DB_URL)
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    get_settings.cache_clear()
    get_preview_engine.cache_clear()
    get_preview_session_factory.cache_clear()

    client = TestClient(create_app(get_settings()))
    resp = client.post(
        "/api/v1/preview/career-guidance/recommendations",
        json={
            "qualification": "fsc_pre_eng",
            "subject_group": "pre_engineering",
            "subjects": ["Mathematics", "Physics", "Chemistry"],
            "obtained_marks": 880,
            "total_marks": 1100,
            "preferred_degree_query": "BS Software Engineering",
            "preferred_province": "ICT",
            "preferred_city": "Islamabad",
            "willing_to_relocate": False,
        },
    )
    assert resp.status_code == 200
    for rec in resp.json()["recommendations"]:
        assert rec["overall_status"] == "INSUFFICIENT_INFORMATION"
        wording = (rec["rule_metadata"]["official_wording"] or "").lower()
        assert "gat-general" not in wording
        assert "mphil" not in wording
