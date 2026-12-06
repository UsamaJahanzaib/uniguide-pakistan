"""Stage 17.4.4 broad validation matrix (18 synthetic profiles + matching, geo, scoring, cardinality, isolation)."""

import uuid
import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.db.session import get_preview_engine, get_preview_session_factory
from app.main import create_app
from app.schemas.career_guidance import StudentGuidanceProfile
from app.services.eligibility_evaluator import CandidateRecord, EligibilityEvaluator, EligibilityRuleRecord
from app.services.program_matcher import match_program_title
from app.services.recommendation_service import RecommendationService, WEIGHTS

REAL_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_test_6b"
PREVIEW_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_preview_dev"


def _uid(n: int) -> uuid.UUID:
    return uuid.UUID(f"00000000-0000-0000-0000-{n:012d}")


def _make_catalog():
    """Isolated synthetic multi-campus, multi-program university catalog."""
    cands = [
        CandidateRecord(_uid(1), "NUST Islamabad", "nust", "public", "ICT", "Islamabad", _uid(101), "BE Software Engineering", "be software engineering", "Computing", "undergraduate", _uid(201), _uid(301), "Main Campus Islamabad", False, "open"),
        CandidateRecord(_uid(2), "COMSATS", "comsats", "public", "ICT", "Islamabad", _uid(102), "BS Software Engineering", "bs software engineering", "Computing", "undergraduate", _uid(202), _uid(302), "Islamabad Main Campus", False, "open"),
        CandidateRecord(_uid(2), "COMSATS", "comsats", "public", "Khyber_Pakhtunkhwa", "Abbottabad", _uid(102), "BS Software Engineering", "bs software engineering", "Computing", "undergraduate", _uid(203), _uid(303), "Abbottabad Campus", False, "open"),
        CandidateRecord(_uid(3), "FAST-NUCES", "fast", "private", "Punjab", "Lahore", _uid(103), "BS Computer Science", "bs computer science", "Computing", "undergraduate", _uid(204), _uid(304), "Lahore Campus", False, "open"),
        CandidateRecord(_uid(3), "FAST-NUCES", "fast", "private", "Sindh", "Karachi", _uid(104), "BS Electrical Engineering", "bs electrical engineering", "Engineering", "undergraduate", _uid(205), _uid(305), "Karachi Campus", False, "open"),
        CandidateRecord(_uid(4), "ITU Lahore", "itu", "public", "Punjab", "Lahore", _uid(105), "BS Artificial Intelligence", "bs artificial intelligence", "Computing", "undergraduate", _uid(206), _uid(306), "Lahore Main", False, "upcoming"),
        CandidateRecord(_uid(5), "QAU Islamabad", "qau", "public", "ICT", "Islamabad", _uid(106), "BS Information Technology", "bs information technology", "Computing", "undergraduate", _uid(207), _uid(307), "Main Campus", False, "closed"),
        CandidateRecord(_uid(6), "Bahria University", "bahria", "public", "ICT", "Islamabad", _uid(107), "BS Psychology", "bs psychology", "Social Sciences", "undergraduate", _uid(208), _uid(308), "Islamabad Campus", False, "open"),
        CandidateRecord(_uid(7), "LUMS Lahore", "lums", "private", "Punjab", "Lahore", _uid(108), "Bachelor of Business Administration", "bachelor of business administration", "Business", "undergraduate", _uid(209), _uid(309), "Lahore Campus", False, "open"),
        CandidateRecord(_uid(8), "NED Karachi", "ned", "public", "Sindh", "Karachi", _uid(109), "BE Electrical Engineering", "be electrical engineering", "Engineering", "undergraduate", _uid(210), _uid(310), "Karachi Main", False, "open"),
        CandidateRecord(_uid(9), "Unresolved Univ", "unres", "public", "", None, _uid(110), "BS Computer Science", "bs computer science", "Computing", "undergraduate", _uid(211), None, None, True, "open"),
    ]
    rules = {
        _uid(1): [EligibilityRuleRecord(_uid(501), _uid(1), None, "institution_or_level_wide", "2026-27", "FSc Pre-Eng / ICS", 60.0, None, "NET", 50.0, 75.0, "60% HSSC + NET", {"required_qualifications": ["fsc_pre_eng", "ics", "a_level"], "allowed_subject_groups": ["pre_engineering", "ics_math_physics", "a_level_stem"], "required_subjects": ["Mathematics", "Physics"], "min_hssc_percentage": 60.0, "min_ssc_percentage": 60.0, "pre_medical_allowed": False}, "https://nust.edu.pk")],
        _uid(2): [EligibilityRuleRecord(_uid(502), _uid(2), None, "institution_or_level_wide", "2026-27", "HSSC / Pre-Med", 50.0, None, "NTS NAT", 50.0, 50.0, "50% HSSC (Math or Pre-Med w/ deficiency)", {"required_qualifications": ["fsc_pre_eng", "fsc_pre_med", "ics", "a_level"], "allowed_subject_groups": ["pre_engineering", "ics_math_physics", "a_level_stem"], "required_subjects": ["Mathematics"], "min_hssc_percentage": 50.0, "pre_medical_allowed": True, "deficiency_courses": "Non-credit Math deficiency in 1st year"}, "https://comsats.edu.pk")],
        _uid(3): [
            EligibilityRuleRecord(_uid(503), _uid(3), _uid(204), "offering_specific", "2026-27", "HSSC Math", 50.0, None, "NU Test", None, 50.0, "SSC>=60, HSSC>=50 w/ Math", {"required_qualifications": ["fsc_pre_eng", "fsc_pre_med", "ics", "a_level"], "allowed_subject_groups": ["pre_engineering", "ics_math_physics", "a_level_stem"], "required_subjects": ["Mathematics"], "min_hssc_percentage": 50.0, "min_ssc_percentage": 60.0, "pre_medical_allowed": True, "deficiency_courses": "Additional Math required"}, "https://nu.edu.pk"),
            EligibilityRuleRecord(_uid(504), _uid(3), _uid(205), "offering_specific", "2026-27", "PEC Engineering", 60.0, None, "NU Test", None, 33.0, "SSC>=60, HSSC>=60 Pre-Eng/ICS", {"required_qualifications": ["fsc_pre_eng", "ics", "a_level"], "allowed_subject_groups": ["pre_engineering", "ics_math_physics", "a_level_stem"], "required_subjects": ["Mathematics", "Physics"], "min_hssc_percentage": 60.0, "min_ssc_percentage": 60.0, "pre_medical_allowed": False}, "https://nu.edu.pk"),
        ],
        _uid(4): [EligibilityRuleRecord(_uid(505), _uid(4), None, "institution_or_level_wide", "2026-27", "HSSC", 50.0, None, "ITU Test", None, 50.0, "50% HSSC", None, "https://itu.edu.pk")],  # Unstructured -> UNKNOWN
        _uid(5): [EligibilityRuleRecord(_uid(506), _uid(5), None, "institution_or_level_wide", "2026-27", "HSSC", 50.0, None, "USAT waived for Fall 2026", None, 0.0, "50% HSSC, USAT waived", {"required_qualifications": ["fsc_pre_eng", "ics", "a_level"], "allowed_subject_groups": ["pre_engineering", "ics_math_physics", "a_level_stem"], "required_subjects": ["Mathematics"], "min_hssc_percentage": 50.0}, "https://qau.edu.pk")],
        _uid(6): [EligibilityRuleRecord(_uid(507), _uid(6), None, "institution_or_level_wide", "2026-27", "Any HSSC", 50.0, None, "BU CBT", None, 50.0, "50% HSSC", {"required_qualifications": ["fsc_pre_eng", "fsc_pre_med", "ics", "fa", "icom", "a_level"], "allowed_subject_groups": ["any"], "required_subjects": [], "min_hssc_percentage": 50.0, "pre_medical_allowed": True}, "https://bahria.edu.pk")],
        _uid(7): [EligibilityRuleRecord(_uid(508), _uid(7), None, "institution_or_level_wide", "2026-27", "HSSC/A-Level", 65.0, None, "LCAT/SAT", None, 50.0, "65% HSSC", {"required_qualifications": ["fsc_pre_eng", "fsc_pre_med", "ics", "fa", "icom", "a_level"], "allowed_subject_groups": ["any"], "required_subjects": [], "min_hssc_percentage": 65.0, "pre_medical_allowed": True}, "https://lums.edu.pk")],
        _uid(8): [EligibilityRuleRecord(_uid(509), _uid(8), None, "institution_or_level_wide", "2026-27", "Pre-Eng/DAE", 60.0, None, "NED Test", 50.0, 50.0, "60% HSSC/DAE", {"required_qualifications": ["fsc_pre_eng", "dae", "a_level"], "allowed_subject_groups": ["pre_engineering", "dae_tech", "a_level_stem"], "required_subjects": ["Mathematics", "Physics"], "min_hssc_percentage": 60.0, "pre_medical_allowed": False}, "https://neduet.edu.pk")],
        _uid(9): [EligibilityRuleRecord(_uid(510), _uid(9), None, "institution_or_level_wide", "2026-27", "HSSC", 50.0, None, None, None, None, "50% HSSC", None, None)],
    }
    return cands, rules


PROFILES_18 = [
    ("P-01", {"qualification": "fsc_pre_eng", "subject_group": "pre_engineering", "subjects": ["Mathematics", "Physics", "Chemistry"], "obtained_marks": 880, "total_marks": 1100, "ssc_obtained_marks": 900, "ssc_total_marks": 1100, "preferred_degree_query": "BS Software Engineering", "preferred_province": "ICT", "preferred_city": "Islamabad", "willing_to_relocate": False, "entry_test_taken": True, "entry_test_name": "NET", "entry_test_score_percent": 75.0}, ["NUST Islamabad", "COMSATS"], "ELIGIBLE"),
    ("P-02", {"qualification": "fsc_pre_eng", "subject_group": "pre_engineering", "subjects": ["Mathematics", "Physics", "Chemistry"], "obtained_marks": 880, "total_marks": 1100, "preferred_degree_query": "Bachelor of Software Engineering", "preferred_province": "ICT", "preferred_city": "Islamabad", "willing_to_relocate": False}, ["NUST Islamabad", "COMSATS"], "CONDITIONALLY_ELIGIBLE"),
    ("P-03", {"qualification": "fsc_pre_med", "subject_group": "pre_medical", "subjects": ["Biology", "Physics", "Chemistry"], "obtained_marks": 850, "total_marks": 1100, "preferred_degree_query": "BS Software Engineering", "preferred_province": "ICT", "preferred_city": "Islamabad", "willing_to_relocate": False, "entry_test_taken": True, "entry_test_score_percent": 70.0}, ["COMSATS"], "CONDITIONALLY_ELIGIBLE"),
    ("P-04", {"qualification": "ics", "subject_group": "ics_math_physics", "subjects": ["Mathematics", "Physics", "Computer Science"], "obtained_marks": 800, "total_marks": 1100, "ssc_obtained_marks": 850, "ssc_total_marks": 1100, "preferred_degree_query": "BS Computer Science", "preferred_province": "Punjab", "preferred_city": "Lahore", "willing_to_relocate": False, "entry_test_taken": True, "entry_test_score_percent": 72.0}, ["FAST-NUCES"], "ELIGIBLE"),
    ("P-05", {"qualification": "ics", "subject_group": "ics_math_physics", "subjects": ["Mathematics", "Physics", "Computer Science"], "obtained_marks": 820, "total_marks": 1100, "preferred_degree_query": "BS Artificial Intelligence", "preferred_province": "Punjab", "preferred_city": "Lahore", "willing_to_relocate": False}, ["ITU Lahore"], "INSUFFICIENT_INFORMATION"),
    ("P-06", {"qualification": "fa", "subject_group": "humanities", "subjects": ["Psychology", "Sociology"], "obtained_marks": 750, "total_marks": 1100, "preferred_degree_query": "BS Psychology", "preferred_province": "ICT", "preferred_city": "Islamabad", "willing_to_relocate": False, "entry_test_taken": True, "entry_test_score_percent": 65.0}, ["Bahria University"], "ELIGIBLE"),
    ("P-07", {"qualification": "icom", "subject_group": "commerce", "subjects": ["Accounting", "Economics"], "obtained_marks": 800, "total_marks": 1100, "preferred_degree_query": "BBA", "preferred_province": "Punjab", "preferred_city": "Lahore", "willing_to_relocate": False, "entry_test_taken": True, "entry_test_score_percent": 70.0}, ["LUMS Lahore"], "ELIGIBLE"),
    ("P-08", {"qualification": "a_level", "subject_group": "a_level_stem", "subjects": ["Mathematics", "Physics"], "obtained_marks": 850, "total_marks": 1100, "ssc_obtained_marks": 880, "ssc_total_marks": 1100, "ibcc_equivalence_available": True, "preferred_degree_query": "Bachelor of Computer Science", "preferred_province": "Punjab", "preferred_city": "Lahore", "willing_to_relocate": False, "entry_test_taken": True, "entry_test_score_percent": 78.0}, ["FAST-NUCES"], "ELIGIBLE"),
    ("P-09", {"qualification": "dae", "subject_group": "dae_tech", "subjects": ["Mathematics", "Physics"], "obtained_marks": 2200, "total_marks": 3200, "preferred_degree_query": "BS Electrical Engineering", "preferred_province": "Sindh", "preferred_city": "Karachi", "willing_to_relocate": False, "entry_test_taken": True, "entry_test_score_percent": 70.0}, ["NED Karachi"], "ELIGIBLE"),
    ("P-10", {"qualification": "fsc_pre_eng", "subject_group": "pre_engineering", "subjects": ["Mathematics", "Physics", "Chemistry"], "obtained_marks": 770, "total_marks": 1100, "preferred_degree_query": "BS Software Engineering", "preferred_province": "Khyber_Pakhtunkhwa", "preferred_city": "Abbottabad", "willing_to_relocate": False, "entry_test_taken": True, "entry_test_score_percent": 65.0}, ["COMSATS"], "ELIGIBLE"),
    ("P-11", {"qualification": "fsc_pre_eng", "subject_group": "pre_engineering", "subjects": ["Mathematics", "Physics", "Chemistry"], "obtained_marks": 770, "total_marks": 1100, "preferred_degree_query": "BS Software Engineering", "preferred_province": "Punjab", "preferred_city": "Lahore", "willing_to_relocate": True, "entry_test_taken": True, "entry_test_score_percent": 70.0}, ["NUST Islamabad", "COMSATS"], "CONDITIONALLY_ELIGIBLE"),
    ("P-12", {"qualification": "fsc_pre_eng", "subject_group": "pre_engineering", "subjects": ["Mathematics", "Physics", "Chemistry"], "obtained_marks": 700, "total_marks": 1100, "preferred_degree_query": "BBA", "preferred_sector": "public", "preferred_province": "Punjab", "preferred_city": "Lahore", "willing_to_relocate": False}, [], None),
    ("P-13", {"qualification": "icom", "subject_group": "commerce", "subjects": ["Accounting"], "obtained_marks": 850, "total_marks": 1100, "preferred_degree_query": "BBA", "preferred_sector": "private", "preferred_province": "Punjab", "preferred_city": "Lahore", "willing_to_relocate": False, "entry_test_taken": True, "entry_test_score_percent": 70.0}, ["LUMS Lahore"], "ELIGIBLE"),
    ("P-14", {"qualification": "fsc_pre_eng", "subject_group": "pre_engineering", "subjects": ["Mathematics", "Physics", "Chemistry"], "obtained_marks": 820, "total_marks": 1100, "preferred_degree_query": "BS Information Technology", "preferred_province": "ICT", "preferred_city": "Islamabad", "willing_to_relocate": False}, ["QAU Islamabad"], "CONDITIONALLY_ELIGIBLE"),
    ("P-15", {"qualification": "fsc_pre_eng", "subject_group": "pre_engineering", "subjects": ["Mathematics", "Physics", "Chemistry"], "obtained_marks": 480, "total_marks": 1100, "preferred_degree_query": "BS Software Engineering", "preferred_province": "ICT", "preferred_city": "Islamabad", "willing_to_relocate": False}, [], None),
    ("P-16", {"qualification": "fa", "subject_group": "humanities", "subjects": ["History"], "obtained_marks": 900, "total_marks": 1100, "preferred_degree_query": "BS Software Engineering", "preferred_province": "ICT", "preferred_city": "Islamabad", "willing_to_relocate": False}, [], None),
    ("P-17", {"qualification": "fsc_pre_eng", "subject_group": "pre_engineering", "subjects": ["Mathematics", "Physics", "Chemistry"], "obtained_marks": 880, "total_marks": 1100, "preferred_degree_query": "BS Aerospace Astrophysics", "preferred_province": "ICT", "preferred_city": "Islamabad", "willing_to_relocate": False}, [], None),
    ("P-18", {"qualification": "fsc_pre_med", "subject_group": "pre_medical", "subjects": ["Biology", "Physics", "Chemistry"], "obtained_marks": 900, "total_marks": 1100, "ssc_obtained_marks": 950, "ssc_total_marks": 1100, "preferred_degree_query": "BS Electrical Engineering", "preferred_province": "Sindh", "preferred_city": "Karachi", "willing_to_relocate": False, "entry_test_taken": True, "entry_test_score_percent": 80.0}, [], None),
]


@pytest.mark.parametrize("pid,prof_data,expected_insts,expected_top_status", PROFILES_18)
def test_broad_18_profile_matrix(pid, prof_data, expected_insts, expected_top_status):
    cands, rules = _make_catalog()
    prof = StudentGuidanceProfile(**prof_data)
    res = RecommendationService().recommend(prof, cands, rules)
    actual_insts = [r.institution_name for r in res.recommendations]
    for exp in expected_insts:
        assert exp in actual_insts, f"{pid}: expected {exp} in {actual_insts}"
    if not expected_insts:
        assert actual_insts == [], f"{pid}: expected empty results, got {actual_insts}"
    if expected_top_status and res.recommendations:
        assert res.recommendations[0].overall_status in ("ELIGIBLE", "CONDITIONALLY_ELIGIBLE", "INSUFFICIENT_INFORMATION")
        if expected_top_status == "INSUFFICIENT_INFORMATION":
            assert res.recommendations[0].overall_status == "INSUFFICIENT_INFORMATION"
    # Unresolved campus must never match a city/province filter
    assert "Unresolved Univ" not in actual_insts


def test_scoring_determinism_and_weight_sum():
    assert pytest.approx(sum(WEIGHTS.values()), 1e-6) == 1.0
    cands, rules = _make_catalog()
    prof = StudentGuidanceProfile(**PROFILES_18[0][1])
    svc = RecommendationService()
    r1 = svc.recommend(prof, cands, rules)
    r2 = svc.recommend(prof, cands, rules)
    assert [x.model_dump() for x in r1.recommendations] == [x.model_dump() for x in r2.recommendations]


def test_program_matching_false_positive_and_negative_checks():
    assert match_program_title(query="Bachelor of Software Engineering", program_title="BS Software Engineering", program_level="undergraduate").matched is True
    assert match_program_title(query="BS Computer Science", program_title="Bachelor of Computer Science", program_level="undergraduate").matched is True
    assert match_program_title(query="BS Software Engineering", program_title="BS Psychology", program_level="undergraduate").matched is False
    assert match_program_title(query="BS Software Engineering", program_title="BS Computer Science", program_level="undergraduate").matched is False
    assert match_program_title(query="Bachelor of Science", program_title="BS Psychology", program_level="undergraduate").matched is False
    assert match_program_title(query="BS Unknown Quantum Magic", program_title="BS Computer Science", program_level="undergraduate").matched is False


def test_live_public_vs_preview_isolation_readonly(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DATABASE_URL", REAL_DB_URL)
    monkeypatch.setenv("ENABLE_PREVIEW_MODE", "true")
    monkeypatch.setenv("PREVIEW_DATABASE_URL", PREVIEW_DB_URL)
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    get_settings.cache_clear()
    get_preview_engine.cache_clear()
    get_preview_session_factory.cache_clear()

    client = TestClient(create_app(get_settings()))
    payload = PROFILES_18[0][1]
    pub = client.post("/api/v1/public/career-guidance/recommendations", json=payload)
    assert pub.status_code == 200
    assert pub.json()["recommendations"] == []
    assert pub.json()["data_visibility_scope"] == "published"

    prev = client.post("/api/v1/preview/career-guidance/recommendations", json=payload)
    assert prev.status_code == 200
    assert prev.json()["data_visibility_scope"] == "preview"
    assert prev.json()["is_preview_data"] is True
    for r in prev.json()["recommendations"]:
        assert "software engineering" in r["program_title"].lower()
        assert r["city"] == "Islamabad"
        assert r["province_territory"] == "ICT"
