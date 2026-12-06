"""Stage 17.4.5 regression tests for DEF-17.4.4-01 (parenthesized titles) and DEF-17.4.4-02 (provenance & session)."""

import uuid
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.db.session import get_preview_engine, get_preview_session_factory
from app.main import create_app
from app.schemas.career_guidance import StudentGuidanceProfile
from app.services.eligibility_evaluator import CandidateRecord, EligibilityEvaluator, EligibilityRuleRecord
from app.services.program_matcher import match_program_title

REAL_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_test_6b"
PREVIEW_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_preview_dev"


def _uid(n: int) -> uuid.UUID:
    return uuid.UUID(f"00000000-0000-0000-0000-{n:012d}")


def _profile(**overrides) -> StudentGuidanceProfile:
    data = {
        "qualification": "fsc_pre_eng",
        "subject_group": "pre_engineering",
        "subjects": ["Mathematics", "Physics", "Chemistry"],
        "obtained_marks": 880,
        "total_marks": 1100,
        "ssc_obtained_marks": 900,
        "ssc_total_marks": 1100,
        "preferred_degree_query": "BS Electrical Engineering",
        "preferred_sector": "both",
        "preferred_province": "Sindh",
        "preferred_city": "Karachi",
        "willing_to_relocate": False,
        "entry_test_taken": True,
        "entry_test_name": "NU Test",
        "entry_test_score_percent": 75.0,
    }
    data.update(overrides)
    return StudentGuidanceProfile(**data)


def _cand(admission_status: str | None = "open") -> CandidateRecord:
    return CandidateRecord(
        institution_id=_uid(1),
        institution_name="FAST-NUCES",
        institution_slug="fast-nuces",
        sector="private",
        province_territory="Sindh",
        city="Karachi",
        program_id=_uid(2),
        program_title="Bachelor of Science (Electrical Engineering)",
        normalized_title="bachelor of science (electrical engineering)",
        discipline_broad="Engineering",
        level="undergraduate",
        offering_id=_uid(3),
        campus_id=_uid(4),
        campus_name="Karachi Campus",
        is_campus_unresolved=False,
        admission_status=admission_status,
    )


def _rule(
    idx: int = 1,
    *,
    session: str | None = "2026-27",
    source_url: str | None = "https://www.nu.edu.pk/Admissions/EligibilityCriteria",
    structured: bool = True,
    scope: str = "offering_specific",
    offering_id: uuid.UUID | None = None,
) -> EligibilityRuleRecord:
    return EligibilityRuleRecord(
        rule_id=_uid(500 + idx),
        institution_id=_uid(1),
        offering_id=offering_id,
        scope_type=scope,
        academic_session=session,
        applicant_qualification="HSSC",
        minimum_marks_percent=60.0,
        minimum_grade=None,
        entry_test_name="NU Test",
        entry_test_minimum=None,
        entry_test_weight_percent=33.0,
        official_wording="SSC >= 60%, HSSC >= 60%.",
        structured_criteria={
            "required_qualifications": ["fsc_pre_eng", "ics", "a_level"],
            "allowed_subject_groups": ["pre_engineering", "ics_math_physics", "a_level_stem"],
            "required_subjects": ["Mathematics", "Physics"],
            "min_hssc_percentage": 60.0,
            "min_ssc_percentage": 60.0,
            "pre_medical_allowed": False,
        }
        if structured
        else None,
        source_url=source_url,
    )


# --- DEF-17.4.4-01 Tests ---
def test_def01_parenthesized_titles_match_legitimate_equivalents():
    assert match_program_title(query="BS Electrical Engineering", program_title="Bachelor of Science (Electrical Engineering)", program_level="undergraduate").matched is True
    assert match_program_title(query="BS Electrical Engineering", program_title="Bachelor of Science in Electrical Engineering", program_level="undergraduate").matched is True
    assert match_program_title(query="BS Computer Science", program_title="Bachelor of Science (Computer Science)", program_level="undergraduate").matched is True
    assert match_program_title(query="BS Artificial Intelligence", program_title="Bachelor of Science (Artificial Intelligence)", program_level="undergraduate").matched is True


def test_def01_parenthesized_titles_never_cross_match():
    assert match_program_title(query="BS Software Engineering", program_title="Bachelor of Science (Electrical Engineering)", program_level="undergraduate").matched is False
    assert match_program_title(query="BS Computer Science", program_title="Bachelor of Science (Electrical Engineering)", program_level="undergraduate").matched is False
    assert match_program_title(query="BS Electrical Engineering", program_title="Bachelor of Science (Psychology)", program_level="undergraduate").matched is False
    assert match_program_title(query="BS Artificial Intelligence", program_title="Bachelor of Science (Computer Science)", program_level="undergraduate").matched is False


def test_def01_live_fast_karachi_ee_preview(monkeypatch):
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
            "preferred_degree_query": "BS Electrical Engineering",
            "preferred_province": "Sindh",
            "preferred_city": "Karachi",
            "willing_to_relocate": False,
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["recommendations"]) >= 1
    names = [r["institution_name"] for r in body["recommendations"]]
    assert "National University of Computer & Emerging Sciences" in names
    for r in body["recommendations"]:
        assert r["city"] == "Karachi"
        assert r["province_territory"] == "Sindh"
        assert "electrical engineering" in r["program_title"].lower()


# --- DEF-17.4.4-02 Tests ---
def test_def02_verified_current_session_satisfied():
    ev = EligibilityEvaluator().evaluate(_profile(), _cand("open"), [_rule(offering_id=_uid(3))])
    assert ev.overall_status == "ELIGIBLE"
    dim = next(d for d in ev.dimension_checks if d.dimension == "rule_verification_and_session")
    assert dim.status == "SATISFIED"


def test_def02_historical_session_conditional():
    ev = EligibilityEvaluator().evaluate(_profile(), _cand("open"), [_rule(session="2023-24", offering_id=_uid(3))])
    assert ev.overall_status == "CONDITIONALLY_ELIGIBLE"
    dim = next(d for d in ev.dimension_checks if d.dimension == "rule_verification_and_session")
    assert dim.status == "CONDITIONAL"
    assert "Historical" in dim.detail


def test_def02_stale_and_undated_admission_state_conditional():
    ev_stale = EligibilityEvaluator().evaluate(_profile(), _cand("stale_open_claim"), [_rule(offering_id=_uid(3))])
    assert ev_stale.overall_status == "CONDITIONALLY_ELIGIBLE"
    dim_s = next(d for d in ev_stale.dimension_checks if d.dimension == "rule_verification_and_session")
    assert dim_s.status == "CONDITIONAL"
    assert "stale_open_claim" in dim_s.detail

    ev_undated_adm = EligibilityEvaluator().evaluate(_profile(), _cand("unknown_undated"), [_rule(offering_id=_uid(3))])
    assert ev_undated_adm.overall_status == "CONDITIONALLY_ELIGIBLE"
    dim_u = next(d for d in ev_undated_adm.dimension_checks if d.dimension == "rule_verification_and_session")
    assert dim_u.status == "CONDITIONAL"
    assert "unknown_undated" in dim_u.detail


def test_def02_missing_source_url_unknown():
    ev = EligibilityEvaluator().evaluate(_profile(), _cand("open"), [_rule(source_url=None, offering_id=_uid(3))])
    assert ev.overall_status == "INSUFFICIENT_INFORMATION"
    dim = next(d for d in ev.dimension_checks if d.dimension == "rule_verification_and_session")
    assert dim.status == "UNKNOWN"


def test_def02_missing_academic_session_unknown():
    ev = EligibilityEvaluator().evaluate(_profile(), _cand("open"), [_rule(session=None, offering_id=_uid(3))])
    assert ev.overall_status == "INSUFFICIENT_INFORMATION"
    dim = next(d for d in ev.dimension_checks if d.dimension == "rule_verification_and_session")
    assert dim.status == "UNKNOWN"


def test_def02_ambiguous_multi_rule_conditional():
    r1 = _rule(idx=1, scope="institution_or_level_wide", offering_id=None)
    r2 = _rule(idx=2, scope="institution_or_level_wide", offering_id=None)
    ev = EligibilityEvaluator().evaluate(_profile(), _cand("open"), [r1, r2])
    assert ev.overall_status == "CONDITIONALLY_ELIGIBLE"
    dim = next(d for d in ev.dimension_checks if d.dimension == "rule_verification_and_session")
    assert dim.status == "CONDITIONAL"


def test_def02_unstructured_criteria_unknown():
    ev = EligibilityEvaluator().evaluate(_profile(), _cand("open"), [_rule(structured=False, offering_id=_uid(3))])
    assert ev.overall_status == "INSUFFICIENT_INFORMATION"
    dim = next(d for d in ev.dimension_checks if d.dimension == "rule_verification_and_session")
    assert dim.status == "UNKNOWN"
