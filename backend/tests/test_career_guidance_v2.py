"""Career Guidance v2 tests: discovery, matcher normalisation, entry-test
name matching, categories, alternative pathways, undecided path, and soft
fee/scholarship/mode scoring. All synthetic fixtures; no live data."""

import json
import os
import uuid
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_preview_engine, get_preview_session_factory
from app.main import create_app
from app.repositories.career_guidance import CareerGuidanceRepository
from app.schemas.career_guidance import FeeSummary, StudentGuidanceProfile
from app.services.career_discovery import (
    canonical_degree_key,
    derive_category,
    expand_search_tokens,
    explore_suggestions,
    is_junk_title,
)
from app.services.eligibility_evaluator import (
    CandidateRecord,
    EligibilityEvaluator,
    EligibilityRuleRecord,
)
from app.services.program_matcher import match_program_title
from app.services.recommendation_service import RecommendationService

REAL_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_test_6b"


def _uid(n: int) -> uuid.UUID:
    return uuid.UUID(f"00000000-0000-0000-0000-{n:012d}")


# --- discovery ------------------------------------------------------------

def test_alias_expansion():
    assert expand_search_tokens("BSCS") == ["computer", "science"]
    assert expand_search_tokens("AI") == ["artificial", "intelligence"]
    assert expand_search_tokens("MBBS") == ["mbbs"]
    assert expand_search_tokens("BS AI") == ["artificial", "intelligence"]
    assert expand_search_tokens("DPT") == ["physiotherapy"]


def test_canonical_key_groups_variants_but_not_distinct_degrees():
    cs_a = canonical_degree_key("BS (Computer Science)")
    assert cs_a == canonical_degree_key("BSc. Computer Science")
    assert cs_a == canonical_degree_key("BS in Computer Science")
    assert cs_a == canonical_degree_key("BS Computer Science (BS CS)")
    assert cs_a != canonical_degree_key("BS Software Engineering")
    assert cs_a != canonical_degree_key("ADP Computer Science")
    assert cs_a != canonical_degree_key("BS Computer Science - Post ADP")


def test_junk_titles_detected():
    assert is_junk_title("MBBS Fee Structure") is True
    assert is_junk_title("BS Computer Science Morning - 2nd Merit List") is True
    assert is_junk_title("BS Nursing Prospectus") is True
    assert is_junk_title("BS Computer Science") is False
    assert is_junk_title("BS Psychology") is False


def test_derived_categories():
    assert derive_category("BS Computer Science") == "computing"
    assert derive_category("BS Software Engineering") == "computing"
    assert derive_category("BS Civil Engineering") == "engineering"
    assert derive_category("MBBS") == "medical_health"
    assert derive_category("Doctor of Physiotherapy (DPT)") == "medical_health"
    assert derive_category("BBA") == "business"
    assert derive_category("LLB") == "law"
    assert derive_category("BS Psychology") == "social_sciences"
    assert derive_category("BS Mathematics") == "natural_sciences"
    assert derive_category("BSc Agriculture") == "agriculture"
    assert derive_category("BS English") == "humanities"
    assert derive_category("BS Education") == "education"
    assert derive_category("Bachelor of Architecture") == "arts_design"


def test_explore_suggestions():
    sugg = explore_suggestions(["Mathematics"], ["analytical"])
    keys = [s["category_key"] for s in sugg]
    assert "computing" in keys
    assert all(s["why"] for s in sugg)
    assert all(s["degree_examples"] for s in sugg)
    assert explore_suggestions([], []) == []
    assert explore_suggestions(["Biology"], [])[0]["category_key"] == "medical_health"


# --- matcher normalisation + professional degrees -------------------------

def test_matcher_punctuation_and_case_variants():
    assert match_program_title(query="BS in Computer Science", program_title="BS Computer Science", program_level="undergraduate").matched is True
    assert match_program_title(query="BS Computer Science", program_title="BS-Computer Sciences", program_level="undergraduate").matched is True
    assert match_program_title(query="BS Computer Science", program_title="BS Computer Science (BS CS)", program_level="undergraduate").matched is True
    assert match_program_title(query="BSCS", program_title="BS Computer Science", program_level="undergraduate").matched is True
    assert match_program_title(query="BS in Applied Psychology", program_title="BS Applied Psychology", program_level="undergraduate").matched is True


def test_matcher_still_strict():
    assert match_program_title(query="BS Computer Science", program_title="BS Software Engineering", program_level="undergraduate").matched is False
    assert match_program_title(query="BS Computer Science", program_title="BS Computer Science - Post ADP", program_level="undergraduate").matched is False
    assert match_program_title(query="BS Unknown Quantum Magic", program_title="BS Computer Science", program_level="undergraduate").matched is False


def test_matcher_professional_degrees_reachable_with_level_all():
    assert match_program_title(query="MBBS", program_title="MBBS", program_level="professional", expected_level="all").matched is True
    assert match_program_title(query="MBBS", program_title="Bachelor of Medicine, Bachelor of Surgery (MBBS)", program_level="professional", expected_level="all").matched is True
    assert match_program_title(query="MBBS", program_title="MBBS", program_level="professional", expected_level="undergraduate").matched is False
    assert match_program_title(query="DPT", program_title="Doctor of Physiotherapy (DPT)", program_level="professional", expected_level="all").matched is True
    # Junk MBBS rows never match the canonical degree.
    assert match_program_title(query="MBBS", program_title="MBBS Fee Structure", program_level="professional", expected_level="all").matched is False


# --- profile schema ---------------------------------------------------------

def test_profile_degree_query_optional_and_level_validated():
    prof = _base_profile(preferred_degree_query=None)
    assert prof.preferred_degree_query is None
    assert prof.level == "all"
    with pytest.raises(ValidationError):
        _base_profile(level="bogus")
    with pytest.raises(ValidationError):
        _base_profile(preferred_mode="telepathic")
    with pytest.raises(ValidationError):
        _base_profile(preferred_degree_query=" ")


def test_entry_test_status_syncs_with_bool():
    prof = _base_profile(entry_test_status="planned", entry_test_taken=False)
    assert prof.entry_test_taken is False
    prof2 = _base_profile(entry_test_status="taken", entry_test_taken=False)
    assert prof2.entry_test_taken is True
    assert prof2.entry_test_status == "taken"


# --- evaluator: entry-test name matching ------------------------------------

def _make_candidate(idx, *, name, program_title="BS Computer Science", level="undergraduate", mode=None, is_alternative=False, source_query=None):
    return CandidateRecord(
        institution_id=_uid(100 + idx),
        institution_name=name,
        institution_slug=name.lower().replace(" ", "-"),
        sector="public",
        province_territory="Punjab",
        city="Lahore",
        program_id=_uid(200 + idx),
        program_title=program_title,
        normalized_title=program_title.lower(),
        discipline_broad="Computing",
        level=level,
        offering_id=_uid(300 + idx),
        campus_id=_uid(400 + idx),
        campus_name=f"{name} Main Campus",
        is_campus_unresolved=False,
        admission_status="open",
        mode=mode,
        source_query=source_query,
        is_alternative=is_alternative,
    )


def _make_rule(idx, *, entry_test="Institutional Test", entry_test_min=None,
               min_hssc=50.0, min_ssc=60.0, allowed_groups=None, req_subjects=None,
               req_quals=None, pre_med_allowed=True,
               deficiency="6 credit hours Math deficiency in 1st year",
               entry_test_required=True):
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
            "required_qualifications": req_quals or ["fsc_pre_eng", "fsc_pre_med", "ics", "a_level"],
            "allowed_subject_groups": allowed_groups or ["pre_engineering", "ics_math_physics", "a_level_stem"],
            "required_subjects": req_subjects if req_subjects is not None else ["Mathematics"],
            "min_hssc_percentage": min_hssc,
            "min_ssc_percentage": min_ssc,
            "pre_medical_allowed": pre_med_allowed,
            "deficiency_courses": deficiency,
            "ibcc_equivalence_required": True,
            "entry_test_required": entry_test_required,
        },
        source_url="https://example.edu.pk/admissions",
    )


def _base_profile(**overrides):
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


def test_entry_test_wrong_name_is_unknown_never_satisfied():
    cand = _make_candidate(1, name="Alpha University")
    rule = _make_rule(1, entry_test="NTS NAT")
    prof = _base_profile(entry_test_name="NET")
    ev = EligibilityEvaluator().evaluate(prof, cand, [rule])
    check = next(c for c in ev.dimension_checks if c.dimension == "entry_test_requirement")
    assert check.status == "UNKNOWN"
    assert "NET" in check.detail and "NTS NAT" in check.detail
    assert ev.overall_status == "INSUFFICIENT_INFORMATION"


def test_entry_test_matching_name_can_satisfy():
    cand = _make_candidate(1, name="Alpha University")
    rule = _make_rule(1, entry_test="NTS NAT")
    prof = _base_profile(entry_test_name="NTS NAT")
    ev = EligibilityEvaluator().evaluate(prof, cand, [rule])
    check = next(c for c in ev.dimension_checks if c.dimension == "entry_test_requirement")
    assert check.status == "SATISFIED"
    assert ev.overall_status == "ELIGIBLE"


# --- service: categories, alternatives, undecided, ineligible -------------

def test_recommendation_categories_and_cap():
    prof = _base_profile()
    cands = [_make_candidate(i, name=f"Univ {i}") for i in range(1, 5)]
    rules = {c.institution_id: [_make_rule(i)] for i, c in enumerate(cands, start=1)}
    res = RecommendationService().recommend(prof, cands, rules)
    assert len(res.recommendations) == 3  # max 3 per category, never padded beyond
    assert all(r.recommendation_category == "strong_match" for r in res.recommendations)
    assert all(r.overall_status == "ELIGIBLE" for r in res.recommendations)


def test_alternative_pathway_category():
    prof = _base_profile(alternative_degree_queries=["BS Psychology"])
    cs = _make_candidate(1, name="CS Univ")
    psy = _make_candidate(
        2, name="Psy Univ", program_title="BS Psychology",
        is_alternative=True, source_query="BS Psychology",
    )
    rules = {
        cs.institution_id: [_make_rule(1)],
        psy.institution_id: [_make_rule(2)],
    }
    # Psychology rule must accept this profile's subjects: reuse the CS rule
    # shape (it accepts pre_engineering + Mathematics), so both are ELIGIBLE.
    res = RecommendationService().recommend(prof, [cs, psy], rules)
    assert len(res.recommendations) == 2
    alt = next(r for r in res.recommendations if r.institution_name == "Psy Univ")
    assert alt.recommendation_category == "alternative_pathway"
    assert res.recommendations[0].recommendation_category == "strong_match"


def test_undecided_profile_returns_explore_suggestions():
    prof = _base_profile(preferred_degree_query=None)
    res = RecommendationService().recommend(prof, [], {})
    assert res.recommendations == []
    assert res.explore_suggestions
    assert any(s.category_key == "computing" for s in res.explore_suggestions)
    ev = RecommendationService().evaluate_candidates(prof, [], {})
    assert ev.evaluations == []
    assert ev.explore_hint is not None


def test_ineligible_explained_separate_from_recommendations():
    prof = _base_profile(obtained_marks=480, total_marks=1100)  # 43.64% < 50% min
    cand = _make_candidate(1, name="Min 50 Univ")
    rule = _make_rule(1)
    res = RecommendationService().recommend(prof, [cand], {cand.institution_id: [rule]})
    assert res.recommendations == []
    assert len(res.ineligible_explained) == 1
    item = res.ineligible_explained[0]
    assert item.recommendation_category == "ineligible_explained"
    assert item.overall_status == "INELIGIBLE"
    assert item.unmet_requirements
    assert len(res.excluded_candidates) == 1
    assert "INELIGIBLE" in res.excluded_candidates[0].exclusion_reason


def test_fee_affordability_soft_bonus_only_with_verified_fee():
    # preferred_city=None keeps the base score below the 1.0 clamp so the
    # +/-0.02 bonus is observable.
    prof = _base_profile(preferred_city=None)
    cand = _make_candidate(1, name="Fee Univ")
    rule = _make_rule(1)
    rules = {cand.institution_id: [rule]}
    base = RecommendationService().recommend(prof, [cand], rules)
    fee = FeeSummary(
        schedule_id=_uid(900), academic_session="2026-27", currency="PKR",
        billing_basis="per_semester", total_amount=100000.0,
        tuition_amount=90000.0, source_url="https://example.edu.pk/fees",
    )
    within = RecommendationService().recommend(
        _base_profile(preferred_city=None, budget_pkr_per_semester=150000.0), [cand], rules,
        fee_by_offering={cand.offering_id: fee},
    )
    over = RecommendationService().recommend(
        _base_profile(preferred_city=None, budget_pkr_per_semester=50000.0), [cand], rules,
        fee_by_offering={cand.offering_id: fee},
    )
    assert within.recommendations[0].fees is not None
    assert within.recommendations[0].fees.total_amount == 100000.0
    assert within.recommendations[0].ranking_score == pytest.approx(
        base.recommendations[0].ranking_score + 0.02
    )
    assert not over.recommendations
    assert "budget" in over.excluded_candidates[0].exclusion_reason
    general = RecommendationService().recommend(
        _base_profile(preferred_city=None, budget_pkr_per_semester=50000), [cand], rules,
        fee_by_institution={cand.institution_id: fee},
    )
    assert general.recommendations[0].fees is None
    assert general.recommendations[0].score_breakdown["fee_affordability"] == 0
    # No fee data + budget given: neutral, never a penalty.
    no_fee = RecommendationService().recommend(
        _base_profile(preferred_city=None, budget_pkr_per_semester=50000.0), [cand], rules
    )
    assert no_fee.recommendations[0].ranking_score == pytest.approx(
        base.recommendations[0].ranking_score
    )
    assert no_fee.recommendations[0].fees is None


def test_scholarship_and_mode_soft_bonuses():
    # preferred_city=None keeps the base score below the 1.0 clamp so the
    # bonuses are observable.
    prof = _base_profile(preferred_city=None, scholarship_required=True, preferred_mode="online")
    cand = _make_candidate(1, name="Mode Univ", mode="online")
    rule = _make_rule(1)
    rules = {cand.institution_id: [rule]}
    base = RecommendationService().recommend(_base_profile(preferred_city=None), [cand], rules)
    boosted = RecommendationService().recommend(
        prof, [cand], rules, scholarship_counts={cand.institution_id: 2}
    )
    item = boosted.recommendations[0]
    assert item.scholarships_available is True
    assert item.scholarship_count == 2
    assert item.ranking_score == pytest.approx(
        base.recommendations[0].ranking_score + 0.04
    )
    # Scholarship required but none published: neutral, no penalty.
    none_pub = RecommendationService().recommend(
        prof, [cand], rules, scholarship_counts={}
    )
    assert none_pub.recommendations[0].ranking_score == pytest.approx(
        base.recommendations[0].ranking_score + 0.02  # mode only
    )


def test_preferred_cities_filter():
    prof = _base_profile(
        preferred_city=None, preferred_cities=["Lahore", "Islamabad"],
        willing_to_relocate=False,
    )
    lhr = _make_candidate(1, name="Lahore Univ", program_title="BS Computer Science")
    khi = _make_candidate(
        2, name="Khi Univ", program_title="BS Computer Science",
    )
    khi = CandidateRecord(**{**khi.__dict__, "city": "Karachi", "province_territory": "Sindh"})
    rules = {lhr.institution_id: [_make_rule(1)], khi.institution_id: [_make_rule(2)]}
    res = RecommendationService().recommend(prof, [lhr, khi], rules)
    assert [r.institution_name for r in res.recommendations] == ["Lahore Univ"]


# --- API: explore + undecided (no DB access needed for these paths) --------

def _client(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DATABASE_URL", REAL_DB_URL)
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    get_settings.cache_clear()
    get_preview_engine.cache_clear()
    get_preview_session_factory.cache_clear()
    return TestClient(create_app(get_settings()))


def _client_with_dummy_db(monkeypatch):
    """The local test DB has no uniguide_public_ro role, so the real
    get_public_db dependency fails at SET LOCAL ROLE before the handler
    runs. The undecided path never queries the DB, so a dummy session is
    a faithful stand-in for it here."""
    from app.db.session import get_public_db

    client = _client(monkeypatch)
    client.app.dependency_overrides[get_public_db] = lambda: object()
    return client


def test_api_explore(monkeypatch):
    client = _client(monkeypatch)
    resp = client.get(
        "/api/v1/public/career-guidance/explore",
        params={"subjects": "Mathematics", "interests": "analytical"},
    )
    assert resp.status_code == 200
    keys = [s["category_key"] for s in resp.json()["suggestions"]]
    assert "computing" in keys


def test_api_undecided_recommendations(monkeypatch):
    client = _client_with_dummy_db(monkeypatch)
    payload = {
        "qualification": "fsc_pre_eng",
        "subject_group": "pre_engineering",
        "subjects": ["Mathematics", "Physics", "Chemistry"],
        "obtained_marks": 850,
        "total_marks": 1100,
    }
    resp = client.post("/api/v1/public/career-guidance/recommendations", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["recommendations"] == []
    assert body["explore_suggestions"]
    assert any(s["category_key"] == "computing" for s in body["explore_suggestions"])
    ev = client.post("/api/v1/public/career-guidance/evaluate", json=payload)
    assert ev.status_code == 200
    assert ev.json()["evaluations"] == []
    assert ev.json()["explore_hint"]


# --- scenario coverage additions (brief §9.4) -------------------------------
# Each test names the scenario it covers. Service/evaluator tests use the
# synthetic CandidateRecord/EligibilityRuleRecord harness; DB-backed tests
# below use TEMPORARY tables shadowing the published_* views (same pattern
# as test_public_university_search.py) — nothing permanent is touched.


# Scenario 2: FSc Pre-Med -> MBBS (professional level) is ELIGIBLE when the
# populated rule accepts pre-medical + Biology + MDCAT.
def test_fsc_pre_med_mbbs_professional_eligible():
    prof = _base_profile(
        qualification="fsc_pre_med",
        subject_group="pre_medical",
        subjects=["Biology", "Physics", "Chemistry"],
        preferred_degree_query="MBBS",
        entry_test_name="MDCAT",
        entry_test_score_percent=80.0,
    )
    cand = _make_candidate(1, name="Med Univ", program_title="MBBS", level="professional")
    rule = _make_rule(
        1,
        entry_test="MDCAT",
        entry_test_min=60.0,
        min_hssc=60.0,
        req_quals=["fsc_pre_med"],
        allowed_groups=["pre_medical"],
        req_subjects=["Biology"],
        pre_med_allowed=True,
        deficiency=None,
    )
    ev = EligibilityEvaluator().evaluate(prof, cand, [rule])
    assert ev.overall_status == "ELIGIBLE"
    assert ev.unmet_requirements == []
    assert ev.unknown_requirements == []


# Scenario 3: FA -> humanities/social sciences via phrase match.
def test_fa_humanities_english_eligible():
    prof = _base_profile(
        qualification="fa",
        subject_group="humanities",
        subjects=["English", "Economics", "Civics"],
        preferred_degree_query="BS English",
        entry_test_taken=False,
        entry_test_name=None,
        entry_test_score_percent=None,
        entry_test_status="not_taken",
    )
    cand = _make_candidate(1, name="Arts Univ", program_title="BS English")
    rule = _make_rule(
        1,
        entry_test=None,
        entry_test_required=False,
        req_quals=["fa", "fsc_pre_eng"],
        allowed_groups=["humanities", "pre_engineering"],
        req_subjects=["English"],
        min_ssc=None,
    )
    ev = EligibilityEvaluator().evaluate(prof, cand, [rule])
    assert ev.overall_status == "ELIGIBLE"
    # The phrase match itself (non-canonical degree) resolves at the matcher.
    assert match_program_title(
        query="BS English", program_title="BS English", program_level="undergraduate"
    ).matched is True


# Scenario 5: DAE -> engineering pathways where the rule allows dae_tech.
def test_dae_engineering_pathway_eligible():
    prof = _base_profile(
        qualification="dae",
        subject_group="dae_tech",
        subjects=["Mathematics", "Physics", "Electrical Technology"],
        preferred_degree_query="BE Civil Engineering",
    )
    cand = _make_candidate(1, name="Tech Univ", program_title="BE Civil Engineering")
    rule = _make_rule(
        1,
        req_quals=["dae", "fsc_pre_eng"],
        allowed_groups=["dae_tech", "pre_engineering"],
        req_subjects=["Mathematics"],
    )
    ev = EligibilityEvaluator().evaluate(prof, cand, [rule])
    assert ev.overall_status == "ELIGIBLE"
    assert match_program_title(
        query="BE Civil Engineering", program_title="BE Civil Engineering",
        program_level="undergraduate",
    ).matched is True


# Scenario 10: qualification in progress -> CONDITIONAL, never ELIGIBLE.
def test_qualification_in_progress_is_conditional_never_eligible():
    cand = _make_candidate(1, name="Alpha University")
    rule = _make_rule(1)
    for status in ("awaiting_results", "expected_marks"):
        prof = _base_profile(result_status=status)
        ev = EligibilityEvaluator().evaluate(prof, cand, [rule])
        assert ev.overall_status == "CONDITIONALLY_ELIGIBLE", status
        assert ev.overall_status != "ELIGIBLE"
        assert any("minimum_percentage" in c for c in ev.conditional_requirements)
        assert any("hssc_requirement" in c for c in ev.conditional_requirements)
    # Control: completed results with the same marks are ELIGIBLE.
    ev_done = EligibilityEvaluator().evaluate(_base_profile(result_status="completed"), cand, [rule])
    assert ev_done.overall_status == "ELIGIBLE"


# Scenario 8 (service level): no entry test taken -> CONDITIONAL, never
# ELIGIBLE; the recommendation lands in "suitable", never "strong_match".
def test_no_entry_test_is_conditional_at_service_level():
    prof = _base_profile(
        entry_test_taken=False,
        entry_test_name=None,
        entry_test_score_percent=None,
        entry_test_status="not_taken",
    )
    cand = _make_candidate(1, name="Test Univ")
    rule = _make_rule(1, entry_test="NU Admission Test")
    res = RecommendationService().recommend(prof, [cand], {cand.institution_id: [rule]})
    assert len(res.recommendations) == 1
    item = res.recommendations[0]
    assert item.overall_status == "CONDITIONALLY_ELIGIBLE"
    assert item.recommendation_category == "suitable"
    assert all(r.recommendation_category != "strong_match" for r in res.recommendations)
    assert any("entry_test_requirement" in c for c in item.conditional_requirements)


def test_entry_test_planned_status_is_conditional():
    prof = _base_profile(entry_test_status="planned", entry_test_taken=False)
    cand = _make_candidate(1, name="Test Univ")
    rule = _make_rule(1, entry_test="NU Admission Test")
    ev = EligibilityEvaluator().evaluate(prof, cand, [rule])
    assert ev.overall_status == "CONDITIONALLY_ELIGIBLE"
    check = next(c for c in ev.dimension_checks if c.dimension == "entry_test_requirement")
    assert check.status == "CONDITIONAL"


# Scenario 12 (extension): unwilling to relocate + unresolved campus ->
# excluded, with the reason naming the unresolved geography; a resolved
# in-province campus is still recommended.
def test_unresolved_campus_excluded_when_not_relocating():
    prof = _base_profile(
        preferred_province="Punjab", preferred_city=None, willing_to_relocate=False
    )
    resolved = _make_candidate(1, name="Resolved Univ")
    unresolved = CandidateRecord(
        **{**_make_candidate(2, name="Unresolved Univ").__dict__,
           "province_territory": "", "city": None, "campus_id": None,
           "is_campus_unresolved": True}
    )
    rules = {
        resolved.institution_id: [_make_rule(1)],
        unresolved.institution_id: [_make_rule(2)],
    }
    res = RecommendationService().recommend(prof, [resolved, unresolved], rules)
    assert [r.institution_name for r in res.recommendations] == ["Resolved Univ"]
    assert [e.institution_name for e in res.excluded_candidates] == ["Unresolved Univ"]
    assert "unresolved" in res.excluded_candidates[0].exclusion_reason.lower()


# Scenario 13: fails a published subject requirement -> INELIGIBLE, with the
# missing subject named in the dimension detail and in ineligible_explained.
def test_missing_required_subject_names_it_ineligible_explained():
    prof = _base_profile(preferred_degree_query="BS Biotechnology")  # Pre-Eng: Mathematics, Physics, Chemistry (no Biology)
    cand = _make_candidate(1, name="Bio Univ", program_title="BS Biotechnology")
    rule = _make_rule(
        1,
        req_quals=["fsc_pre_eng", "fsc_pre_med"],
        allowed_groups=["pre_engineering", "pre_medical"],
        req_subjects=["Biology"],
    )
    ev = EligibilityEvaluator().evaluate(prof, cand, [rule])
    assert ev.overall_status == "INELIGIBLE"
    check = next(c for c in ev.dimension_checks if c.dimension == "required_subjects")
    assert check.status == "NOT_SATISFIED"
    assert "Biology" in check.detail
    assert any("Biology" in u for u in ev.unmet_requirements)
    res = RecommendationService().recommend(prof, [cand], {cand.institution_id: [rule]})
    assert res.recommendations == []
    assert len(res.ineligible_explained) == 1
    assert any("Biology" in u for u in res.ineligible_explained[0].unmet_requirements)


# Scenario 14: unknown eligibility -> INSUFFICIENT_INFORMATION, never
# ELIGIBLE; "no rule at all" and "rule exists but unpopulated" are
# distinguishable by caveat code + rule metadata.
def test_unknown_eligibility_distinguishes_no_rule_vs_unpopulated_rule():
    prof = _base_profile()
    cand = _make_candidate(1, name="Unstructured Univ")

    ev_none = EligibilityEvaluator().evaluate(prof, cand, [])
    assert ev_none.overall_status == "INSUFFICIENT_INFORMATION"
    assert ev_none.overall_status != "ELIGIBLE"
    assert any(c.code == "ELIGIBILITY_UNVERIFIED" for c in ev_none.caveats)
    assert ev_none.rule_metadata.rule_id is None
    assert ev_none.rule_metadata.structured_criteria_populated is False

    unpopulated = EligibilityRuleRecord(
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
    ev_unpop = EligibilityEvaluator().evaluate(prof, cand, [unpopulated])
    assert ev_unpop.overall_status == "INSUFFICIENT_INFORMATION"
    assert ev_unpop.overall_status != "ELIGIBLE"
    assert any(c.code == "STRUCTURED_CRITERIA_UNPOPULATED" for c in ev_unpop.caveats)
    assert ev_unpop.rule_metadata.rule_id == _uid(501)
    assert ev_unpop.rule_metadata.structured_criteria_populated is False
    # The two unknown states are distinguishable, not interchangeable.
    assert {c.code for c in ev_none.caveats} != {c.code for c in ev_unpop.caveats}


# Scenario 11 (extension): restricted budget orders by verified fee; the
# ordering comes only from real fee amounts, never invented ones.
def test_restricted_budget_orders_by_verified_fee():
    cheap = _make_candidate(1, name="Cheap Univ")
    pricey = _make_candidate(2, name="Pricey Univ")
    rules = {cheap.institution_id: [_make_rule(1)], pricey.institution_id: [_make_rule(2)]}
    cheap_fee = FeeSummary(
        schedule_id=_uid(901), academic_session="2026-27", currency="PKR",
        billing_basis="per_semester", total_amount=80000.0, tuition_amount=70000.0,
        source_url="https://example.edu.pk/fees",
    )
    pricey_fee = FeeSummary(
        schedule_id=_uid(902), academic_session="2026-27", currency="PKR",
        billing_basis="per_semester", total_amount=200000.0, tuition_amount=180000.0,
        source_url="https://example.edu.pk/fees",
    )
    prof = _base_profile(preferred_city=None, budget_pkr_per_semester=150000.0)
    # Input order is deliberately pricey-first: ranking must come from fees.
    res = RecommendationService().recommend(
        prof, [pricey, cheap], rules,
        fee_by_offering={cheap.offering_id: cheap_fee, pricey.offering_id: pricey_fee},
    )
    assert [r.institution_name for r in res.recommendations] == ["Cheap Univ"]
    assert res.recommendations[0].fees.total_amount == 80000.0


@pytest.mark.parametrize("field,threshold", [("obtained_marks", 550), ("ssc_obtained_marks", 660)])
def test_cutoff_before_rounding(field, threshold):
    cand = _make_candidate(1, name="Threshold University")
    for offset in (-0.01, 0):
        profile = _base_profile(**{field: threshold + offset})
        result = RecommendationService().recommend(profile, [cand], {cand.institution_id: [_make_rule(1)]})
        assert bool(result.recommendations) == (offset == 0)


def test_junk_pattern_gap_trailing_fee_title():
    assert is_junk_title("BS Computer Science (Fifth Semester Induction) (Morning) Fee") is True


# --- API: validate warnings + 422 (scenarios 6 and 9) ----------------------

def test_api_validate_alevel_ibcc_and_status_warnings(monkeypatch):
    client = _client_with_dummy_db(monkeypatch)
    base = {
        "qualification": "a_level",
        "subject_group": "a_level_stem",
        "subjects": ["Mathematics", "Physics"],
        "obtained_marks": 850,
        "total_marks": 1100,
    }
    no_ibcc = client.post("/api/v1/public/career-guidance/profile/validate", json=base)
    assert no_ibcc.status_code == 200
    assert any("IBCC" in w for w in no_ibcc.json()["warnings"])
    with_ibcc = client.post(
        "/api/v1/public/career-guidance/profile/validate",
        json={**base, "ibcc_equivalence_available": True},
    )
    assert with_ibcc.status_code == 200
    assert not any("IBCC" in w for w in with_ibcc.json()["warnings"])
    awaiting = client.post(
        "/api/v1/public/career-guidance/profile/validate",
        json={**base, "ibcc_equivalence_available": True, "result_status": "awaiting_results"},
    )
    assert any("conditional" in w.lower() for w in awaiting.json()["warnings"])
    planned = client.post(
        "/api/v1/public/career-guidance/profile/validate",
        json={**base, "ibcc_equivalence_available": True, "entry_test_status": "planned"},
    )
    assert any("planned" in w.lower() for w in planned.json()["warnings"])


def test_api_missing_marks_returns_422(monkeypatch):
    client = _client_with_dummy_db(monkeypatch)
    # obtained_marks missing entirely
    r1 = client.post(
        "/api/v1/public/career-guidance/profile/validate",
        json={"qualification": "fsc_pre_eng", "subject_group": "pre_engineering",
              "total_marks": 1100},
    )
    assert r1.status_code == 422
    # obtained exceeds total
    r2 = client.post(
        "/api/v1/public/career-guidance/recommendations",
        json={"qualification": "fsc_pre_eng", "subject_group": "pre_engineering",
              "obtained_marks": 1200, "total_marks": 1100,
              "preferred_degree_query": "BS Computer Science"},
    )
    assert r2.status_code == 422
    # partial SSC pair (obtained without total)
    r3 = client.post(
        "/api/v1/public/career-guidance/profile/validate",
        json={"qualification": "fsc_pre_eng", "subject_group": "pre_engineering",
              "obtained_marks": 850, "total_marks": 1100, "ssc_obtained_marks": 900},
    )
    assert r3.status_code == 422


def test_api_undecided_response_key_is_explore_suggestions(monkeypatch):
    # Pins the backend contract: an undecided /recommendations call returns
    # `explore_suggestions`. NOTE: the frontend currently reads
    # `result.suggestions` (CareerGuidanceResults.tsx:303) and its response
    # type has no `explore_suggestions` field, so these suggestions do not
    # render in the UI until the frontend is aligned to this key.
    client = _client_with_dummy_db(monkeypatch)
    payload = {
        "qualification": "fsc_pre_eng",
        "subject_group": "pre_engineering",
        "subjects": ["Mathematics", "Physics", "Chemistry"],
        "obtained_marks": 850,
        "total_marks": 1100,
    }
    resp = client.post("/api/v1/public/career-guidance/recommendations", json=payload)
    assert resp.status_code == 200
    body = resp.json()
    assert body["recommendations"] == []
    assert body["explore_suggestions"]
    assert "suggestions" not in body


# --- DB-backed repository tests (scenarios 1, 2, 3, 4, 5, 11, 15, 16, 17) --
# TEMPORARY tables shadow the published_* views on one dedicated connection;
# nothing permanent is created, altered, or dropped. Fixtures: 4 institutions,
# 19 programs (2 junk rows), 13 canonical degree groups after grouping.

TEST_DATABASE_URL = os.environ.get("UNIGUIDE_TEST_DATABASE_URL", REAL_DB_URL)

_ALPHA, _BETA, _GAMMA, _DELTA = 1001, 1002, 1003, 1004

_PROGRAMS = [
    # (program_id, institution_id, official_title, normalized_title, discipline_broad, level)
    (1201, _ALPHA, "BS Computer Science", "bs computer science", "Computing", "undergraduate"),
    (1202, _ALPHA, "BS (Computer Science)", "bs (computer science)", "Computing", "undergraduate"),
    (1203, _ALPHA, "BS in Computer Science", "bs in computer science", "Computing", "undergraduate"),
    (1204, _ALPHA, "BS Computer Science Morning - 2nd Merit List", "bs computer science morning - 2nd merit list", "Computing", "undergraduate"),
    (1205, _ALPHA, "BS Artificial Intelligence", "bs artificial intelligence", "Computing", "undergraduate"),
    (1206, _ALPHA, "BS Supply Chain Management", "bs supply chain management", "Business", "undergraduate"),
    (1207, _ALPHA, "BS Dairy Technology", "bs dairy technology", "Agriculture", "undergraduate"),
    (1208, _ALPHA, "BS Psychology", "bs psychology", "Social Sciences", "undergraduate"),
    (1209, _ALPHA, "BS English", "bs english", "Humanities", "undergraduate"),
    (1210, _ALPHA, "MBBS", "mbbs", "Medicine", "professional"),
    (1211, _ALPHA, "MBBS Fee Structure", "mbbs fee structure", "Medicine", "professional"),
    (1212, _ALPHA, "LLB", "llb", "Law", "professional"),
    (1213, _ALPHA, "Bachelor of Laws", "bachelor of laws", "Law", "professional"),
    (1214, _BETA, "BE Civil Engineering", "be civil engineering", "Engineering", "undergraduate"),
    (1215, _BETA, "BS Mathematics", "bs mathematics", "Natural Sciences", "undergraduate"),
    (1216, _GAMMA, "MBBS", "mbbs", "Medicine", "professional"),
    (1217, _GAMMA, "Doctor of Physiotherapy (DPT)", "doctor of physiotherapy (dpt)", "Medicine", "professional"),
    (1218, _DELTA, "BBA", "bba", "Business", "undergraduate"),
    (1219, _DELTA, "BS Economics", "bs economics", "Social Sciences", "undergraduate"),
]

# offering_id = 1300 + (program_id - 1200); campus = the institution's campus.
_CAMPUS_FOR_INST = {_ALPHA: 1101, _BETA: 1102, _GAMMA: 1103, _DELTA: 1104}

_RULES = [
    # (rule_id, institution_id, offering_id, entry_test_name, entry_test_minimum, structured_criteria)
    (1401, _ALPHA, 1301, "Institutional Test", None, {
        "required_qualifications": ["fsc_pre_eng", "fsc_pre_med", "ics", "a_level"],
        "allowed_subject_groups": ["pre_engineering", "ics_math_physics", "a_level_stem"],
        "required_subjects": ["Mathematics"],
        "min_hssc_percentage": 50.0, "min_ssc_percentage": 60.0,
        "pre_medical_allowed": True,
        "deficiency_courses": "6 credit hours Math deficiency in 1st year",
        "ibcc_equivalence_required": True, "entry_test_required": True}),
    (1402, _GAMMA, 1316, "MDCAT", 60.0, {
        "required_qualifications": ["fsc_pre_med"],
        "allowed_subject_groups": ["pre_medical"],
        "required_subjects": ["Biology"],
        "min_hssc_percentage": 60.0, "min_ssc_percentage": 60.0,
        "pre_medical_allowed": True, "deficiency_courses": None,
        "ibcc_equivalence_required": False, "entry_test_required": True}),
    (1403, _BETA, 1314, "Institutional Test", None, {
        "required_qualifications": ["dae", "fsc_pre_eng"],
        "allowed_subject_groups": ["dae_tech", "pre_engineering"],
        "required_subjects": ["Mathematics"],
        "min_hssc_percentage": 50.0, "min_ssc_percentage": 60.0,
        "entry_test_required": True}),
    (1404, _ALPHA, 1309, None, None, {
        "required_qualifications": ["fa", "fsc_pre_eng"],
        "allowed_subject_groups": ["humanities", "pre_engineering"],
        "required_subjects": ["English"],
        "min_hssc_percentage": 50.0, "min_ssc_percentage": None,
        "entry_test_required": False}),
]


@pytest.fixture(scope="module")
def cg_repo():
    engine = create_engine(TEST_DATABASE_URL)
    conn = engine.connect()
    conn.execute(text("""
        CREATE TEMPORARY TABLE published_institutions (
            institution_id UUID PRIMARY KEY, canonical_name TEXT NOT NULL,
            slug TEXT NOT NULL, sector TEXT NOT NULL,
            has_classification_caveat BOOLEAN NOT NULL DEFAULT FALSE)
    """))
    conn.execute(text("""
        CREATE TEMPORARY TABLE published_campuses (
            campus_id UUID PRIMARY KEY, institution_id UUID NOT NULL,
            official_name TEXT NOT NULL, province_territory TEXT, city TEXT)
    """))
    conn.execute(text("""
        CREATE TEMPORARY TABLE published_programs (
            program_id UUID PRIMARY KEY, institution_id UUID NOT NULL,
            official_title TEXT NOT NULL, normalized_title TEXT NOT NULL,
            discipline_broad TEXT, level TEXT NOT NULL, mode TEXT)
    """))
    conn.execute(text("""
        CREATE TEMPORARY TABLE published_program_offerings (
            offering_id UUID PRIMARY KEY, program_id UUID NOT NULL,
            campus_id UUID, is_campus_unresolved BOOLEAN NOT NULL DEFAULT FALSE,
            mode TEXT)
    """))
    conn.execute(text("""
        CREATE TEMPORARY TABLE published_current_admissions (
            institution_id UUID NOT NULL, effective_admission_state TEXT,
            application_deadline_date DATE)
    """))
    conn.execute(text("""
        CREATE TEMPORARY TABLE published_eligibility_rules (
            rule_id UUID PRIMARY KEY, institution_id UUID NOT NULL,
            offering_id UUID, scope_type TEXT, academic_session TEXT,
            applicant_qualification TEXT, minimum_marks_percent DOUBLE PRECISION,
            minimum_grade TEXT, entry_test_name TEXT,
            entry_test_minimum DOUBLE PRECISION, entry_test_weight_percent DOUBLE PRECISION,
            official_wording TEXT, structured_criteria JSONB,
            source_url TEXT, retrieved_at TIMESTAMPTZ)
    """))
    conn.execute(text("""
        CREATE TEMPORARY TABLE published_current_fee_schedules (
            schedule_id UUID PRIMARY KEY, institution_id UUID NOT NULL,
            offering_id UUID, academic_session TEXT, session_end_year INTEGER,
            currency TEXT, billing_basis TEXT, source_url TEXT)
    """))
    conn.execute(text("""
        CREATE TEMPORARY TABLE published_fee_components (
            component_id UUID PRIMARY KEY, schedule_id UUID NOT NULL,
            component_type TEXT, amount DOUBLE PRECISION)
    """))
    conn.execute(text("""
        CREATE TEMPORARY TABLE published_scholarships (
            scholarship_id UUID PRIMARY KEY, institution_id UUID NOT NULL,
            title TEXT)
    """))
    for iid, name, slug, sector in [
        (_ALPHA, "Alpha University", "alpha-university", "public"),
        (_BETA, "Beta University", "beta-university", "private"),
        (_GAMMA, "Gamma Medical College", "gamma-medical-college", "public"),
        (_DELTA, "Delta University", "delta-university", "public"),
    ]:
        conn.execute(
            text("INSERT INTO published_institutions (institution_id, canonical_name, slug, sector) "
                 "VALUES (:iid, :name, :slug, :sector)"),
            {"iid": _uid(iid), "name": name, "slug": slug, "sector": sector},
        )
    for cid, (inst, prov, city) in {
        1101: (_ALPHA, "Punjab", "Lahore"),
        1102: (_BETA, "Sindh", "Karachi"),
        1103: (_GAMMA, "Punjab", "Lahore"),
        1104: (_DELTA, "ICT", "Islamabad"),
    }.items():
        conn.execute(
            text("INSERT INTO published_campuses (campus_id, institution_id, official_name, province_territory, city) "
                 "VALUES (:cid, :inst, :name, :prov, :city)"),
            {"cid": _uid(cid), "inst": _uid(inst), "name": f"Campus {cid}",
             "prov": prov, "city": city},
        )
    for pid, inst, title, norm, disc, level in _PROGRAMS:
        conn.execute(
            text("INSERT INTO published_programs (program_id, institution_id, official_title, normalized_title, discipline_broad, level, mode) "
                 "VALUES (:pid, :inst, :title, :norm, :disc, :level, 'on_campus')"),
            {"pid": _uid(pid), "inst": _uid(inst), "title": title, "norm": norm,
             "disc": disc, "level": level},
        )
        conn.execute(
            text("INSERT INTO published_program_offerings (offering_id, program_id, campus_id, is_campus_unresolved, mode) "
                 "VALUES (:oid, :pid, :cid, FALSE, 'on_campus')"),
            {"oid": _uid(1300 + (pid - 1200)), "pid": _uid(pid),
             "cid": _uid(_CAMPUS_FOR_INST[inst])},
        )
    for inst, state, deadline in [
        (_ALPHA, "open", "2027-06-30"),
        (_BETA, "upcoming", "2027-07-31"),
        (_GAMMA, "open", "2027-06-30"),
        (_DELTA, "open", "2027-05-31"),
    ]:
        conn.execute(
            text("INSERT INTO published_current_admissions (institution_id, effective_admission_state, application_deadline_date) "
                 "VALUES (:inst, :state, :deadline)"),
            {"inst": _uid(inst), "state": state, "deadline": deadline},
        )
    for rid, inst, off, test_name, test_min, sc in _RULES:
        conn.execute(
            text("INSERT INTO published_eligibility_rules "
                 "(rule_id, institution_id, offering_id, scope_type, academic_session, "
                 " applicant_qualification, minimum_marks_percent, entry_test_name, "
                 " entry_test_minimum, entry_test_weight_percent, official_wording, "
                 " structured_criteria, source_url) "
                 "VALUES (:rid, :inst, :off, 'offering_specific', '2026-27', "
                 " 'HSSC / A-Level', 50.0, :test_name, :test_min, 40.0, "
                 " 'Synthetic test fixture rule.', CAST(:sc AS jsonb), 'https://example.edu.pk/admissions')"),
            {"rid": _uid(rid), "inst": _uid(inst),
             "off": _uid(off) if off is not None else None,
             "test_name": test_name, "test_min": test_min, "sc": json.dumps(sc)},
        )
    # Verified fees: Alpha CS offering-linked 100,000 PKR/semester;
    # Beta institution-level 200,000 PKR/semester; Delta schedule with no
    # components (total must be None, never zero); Gamma has no fee data.
    conn.execute(
        text("INSERT INTO published_current_fee_schedules "
             "(schedule_id, institution_id, offering_id, academic_session, session_end_year, currency, billing_basis, source_url) "
             "VALUES (:sid, :inst, :off, '2026-27', 2027, 'PKR', 'per_semester', 'https://example.edu.pk/fees')"),
        {"sid": _uid(1501), "inst": _uid(_ALPHA), "off": _uid(1301)},
    )
    conn.execute(
        text("INSERT INTO published_current_fee_schedules "
             "(schedule_id, institution_id, offering_id, academic_session, session_end_year, currency, billing_basis, source_url) "
             "VALUES (:sid, :inst, NULL, '2026-27', 2027, 'PKR', 'per_semester', 'https://example.edu.pk/fees')"),
        {"sid": _uid(1502), "inst": _uid(_BETA)},
    )
    conn.execute(
        text("INSERT INTO published_current_fee_schedules "
             "(schedule_id, institution_id, offering_id, academic_session, session_end_year, currency, billing_basis, source_url) "
             "VALUES (:sid, :inst, NULL, '2026-27', 2027, 'PKR', 'per_semester', 'https://example.edu.pk/fees')"),
        {"sid": _uid(1503), "inst": _uid(_DELTA)},
    )
    for cid, sid, ctype, amount in [
        (1601, 1501, "tuition", 90000.0),
        (1602, 1501, "other", 10000.0),
        (1603, 1502, "tuition", 200000.0),
    ]:
        conn.execute(
            text("INSERT INTO published_fee_components (component_id, schedule_id, component_type, amount) "
                 "VALUES (:cid, :sid, :ctype, :amount)"),
            {"cid": _uid(cid), "sid": _uid(sid), "ctype": ctype, "amount": amount},
        )
    for sid, inst in [(1701, _ALPHA), (1702, _ALPHA), (1703, _GAMMA)]:
        conn.execute(
            text("INSERT INTO published_scholarships (scholarship_id, institution_id, title) "
                 "VALUES (:sid, :inst, 'Merit Scholarship')"),
            {"sid": _uid(sid), "inst": _uid(inst)},
        )
    conn.commit()
    session = Session(bind=conn)
    try:
        yield CareerGuidanceRepository(session)
    finally:
        session.close()
        conn.close()
        engine.dispose()


def _titles(items):
    return [i.program_title for i in items]


# Scenario 1 + 4 + 15: "BSCS" resolves to the CS group; the three title
# variants are grouped (variant_count 3, offering_count 3) and junk rows
# are excluded from discovery.
def test_degrees_bscs_top_hit_variants_grouped_junk_excluded(cg_repo):
    items, total = cg_repo.list_degrees(q="BSCS")
    assert total == 1
    # Representative is the title-ASC winner among the three variants (all
    # have offering_count 1): "BS (Computer Science)" sorts before
    # "BS Computer Science" because '(' (40) < 'C' (67) at index 3.
    assert items[0].program_title == "BS (Computer Science)"
    assert items[0].variant_count == 3
    assert items[0].offering_count == 3
    assert not any("Merit List" in t or "Fee Structure" in t for t in _titles(items))
    # Same for the full phrase: one group, not three rows.
    items2, total2 = cg_repo.list_degrees(q="Computer Science")
    assert total2 == 1
    assert _titles(items2) == ["BS (Computer Science)"]


# Scenario 15: "AI" must return Artificial Intelligence only — no substring
# false positives ("Supply Chain Management", "Dairy Technology").
def test_degrees_ai_no_substring_false_positives(cg_repo):
    items, total = cg_repo.list_degrees(q="AI")
    assert total == 1
    assert items[0].program_title == "BS Artificial Intelligence"
    assert "BS Supply Chain Management" not in _titles(items)
    assert "BS Dairy Technology" not in _titles(items)


# Scenario 2 + 15: MBBS is reachable at professional level (and via
# level=all), junk "MBBS Fee Structure" is excluded, and the undergraduate
# default correctly returns nothing for a professional-only degree.
def test_degrees_mbbs_professional_reachable_junk_excluded(cg_repo):
    items, total = cg_repo.list_degrees(q="MBBS", level="professional")
    assert total == 1
    assert items[0].program_title == "MBBS"
    assert items[0].offering_count == 2  # Alpha + Gamma merged into one group
    assert "MBBS Fee Structure" not in _titles(items)
    _, total_all = cg_repo.list_degrees(q="MBBS", level="all")
    assert total_all == 1
    _, total_ug = cg_repo.list_degrees(q="MBBS", level="undergraduate")
    assert total_ug == 0


# Scenario 15: "Law" top hit is the LLB group (LLB + Bachelor of Laws
# merged, offering_count 2).
def test_degrees_law_top_hit(cg_repo):
    items, total = cg_repo.list_degrees(q="Law", level="all")
    assert total == 1
    assert items[0].program_title in ("LLB", "Bachelor of Laws")
    assert items[0].offering_count == 2


# Scenario 3 + 15: phrase search finds humanities/social-science degrees.
def test_degrees_psychology_phrase_match(cg_repo):
    items, total = cg_repo.list_degrees(q="Psychology")
    assert total == 1
    assert items[0].program_title == "BS Psychology"
    items_e, total_e = cg_repo.list_degrees(q="English")
    assert total_e == 1
    assert items_e[0].program_title == "BS English"


# Scenario 16: offset pagination returns disjoint pages; total counts
# canonical groups (13), not raw program rows (17 non-junk).
def test_degrees_offset_pagination_disjoint_pages(cg_repo):
    page1, total = cg_repo.list_degrees(limit=5, offset=0)
    page2, total2 = cg_repo.list_degrees(limit=5, offset=5)
    page3, total3 = cg_repo.list_degrees(limit=5, offset=10)
    assert total == total2 == total3 == 13
    assert len(page1) == 5 and len(page2) == 5 and len(page3) == 3
    keys1 = {(i.program_title, i.level) for i in page1}
    keys2 = {(i.program_title, i.level) for i in page2}
    keys3 = {(i.program_title, i.level) for i in page3}
    assert keys1.isdisjoint(keys2) and keys1.isdisjoint(keys3) and keys2.isdisjoint(keys3)
    assert len(keys1 | keys2 | keys3) == 13


# Scenario 17: categories endpoint returns only non-empty categories with
# correct per-category group counts; total_groups counts groups (13).
def test_degree_categories_only_nonempty_correct_counts(cg_repo):
    categories, total_groups = cg_repo.list_degree_categories()
    counts = {c.key: c.count for c in categories}
    assert total_groups == 13
    assert counts == {
        "computing": 2,       # BS Computer Science, BS Artificial Intelligence
        "engineering": 1,     # BE Civil Engineering
        "medical_health": 2,  # MBBS, Doctor of Physiotherapy (DPT)
        "business": 2,        # BS Supply Chain Management, BBA
        "law": 1,             # LLB group
        "social_sciences": 2,  # BS Psychology, BS Economics
        "natural_sciences": 1,  # BS Mathematics
        "agriculture": 1,     # BS Dairy Technology
        "humanities": 1,      # BS English
    }
    assert all(c.count > 0 for c in categories)
    assert sum(counts.values()) == 13


# Scenario 1 (end to end): FSc Pre-Eng fetching "BS Computer Science" gets
# all three title variants as candidates; "BS in Computer Science" matches
# the matcher and the offering-linked rule evaluates ELIGIBLE.
def test_fetch_candidates_fsc_pre_eng_cs_variants_eligible(cg_repo):
    cands, rules, truncated = cg_repo.fetch_candidates_and_rules(
        degree_query="BS Computer Science", level="all"
    )
    assert truncated is False
    assert {c.program_title for c in cands} == {
        "BS Computer Science", "BS (Computer Science)", "BS in Computer Science",
    }
    assert "BS Computer Science Morning - 2nd Merit List" not in {c.program_title for c in cands}
    resp = RecommendationService().evaluate_candidates(_base_profile(), cands, rules)
    assert resp.total_evaluated == 3
    by_title = {e.program_title: e for e in resp.evaluations}
    assert by_title["BS Computer Science"].overall_status == "ELIGIBLE"
    assert by_title["BS in Computer Science"].overall_status == "INSUFFICIENT_INFORMATION"  # no rule linked
    assert by_title["BS (Computer Science)"].overall_status == "INSUFFICIENT_INFORMATION"


# Scenario 4 (end to end): ICS student searching "BSCS" is evaluated
# against the real BS CS candidates and is ELIGIBLE on the ruled offering.
def test_fetch_candidates_ics_bscs_eligible(cg_repo):
    cands, rules, _ = cg_repo.fetch_candidates_and_rules(degree_query="BSCS", level="all")
    assert {c.program_title for c in cands} == {
        "BS Computer Science", "BS (Computer Science)", "BS in Computer Science",
    }
    prof = _base_profile(
        qualification="ics",
        subject_group="ics_math_physics",
        subjects=["Mathematics", "Physics", "Computer Science"],
        preferred_degree_query="BSCS",
    )
    resp = RecommendationService().evaluate_candidates(prof, cands, rules)
    assert any(
        e.program_title == "BS Computer Science" and e.overall_status == "ELIGIBLE"
        for e in resp.evaluations
    )


# Scenario 2 (end to end): FSc Pre-Med fetching "MBBS" reaches the
# professional MBBS candidates (junk excluded); the ruled Gamma offering
# is ELIGIBLE, the unruled Alpha one is INSUFFICIENT_INFORMATION.
def test_fetch_candidates_pre_med_mbbs_end_to_end(cg_repo):
    cands, rules, _ = cg_repo.fetch_candidates_and_rules(degree_query="MBBS", level="all")
    assert {c.program_title for c in cands} == {"MBBS"}
    assert all(c.level == "professional" for c in cands)
    assert len(cands) == 2
    prof = _base_profile(
        qualification="fsc_pre_med",
        subject_group="pre_medical",
        subjects=["Biology", "Physics", "Chemistry"],
        preferred_degree_query="MBBS",
        entry_test_name="MDCAT",
        entry_test_score_percent=80.0,
    )
    resp = RecommendationService().evaluate_candidates(prof, cands, rules)
    assert resp.total_evaluated == 2
    by_inst = {e.institution_name: e for e in resp.evaluations}
    assert by_inst["Gamma Medical College"].overall_status == "ELIGIBLE"
    assert by_inst["Alpha University"].overall_status == "INSUFFICIENT_INFORMATION"


# Scenario 5 (end to end): DAE student fetching "BE Civil Engineering" is
# evaluated ELIGIBLE against the DAE-accepting rule.
def test_fetch_candidates_dae_civil_end_to_end(cg_repo):
    cands, rules, _ = cg_repo.fetch_candidates_and_rules(
        degree_query="BE Civil Engineering", level="all"
    )
    assert [c.program_title for c in cands] == ["BE Civil Engineering"]
    prof = _base_profile(
        qualification="dae",
        subject_group="dae_tech",
        subjects=["Mathematics", "Physics", "Electrical Technology"],
        preferred_degree_query="BE Civil Engineering",
    )
    resp = RecommendationService().evaluate_candidates(prof, cands, rules)
    assert resp.total_evaluated == 1
    assert resp.evaluations[0].overall_status == "ELIGIBLE"


# Scenario 3 (end to end): FA student fetching "BS English" is evaluated
# ELIGIBLE against the humanities-accepting rule.
def test_fetch_candidates_fa_english_end_to_end(cg_repo):
    cands, rules, _ = cg_repo.fetch_candidates_and_rules(
        degree_query="BS English", level="all"
    )
    assert [c.program_title for c in cands] == ["BS English"]
    prof = _base_profile(
        qualification="fa",
        subject_group="humanities",
        subjects=["English", "Economics", "Civics"],
        preferred_degree_query="BS English",
        entry_test_taken=False,
        entry_test_name=None,
        entry_test_score_percent=None,
        entry_test_status="not_taken",
    )
    resp = RecommendationService().evaluate_candidates(prof, cands, rules)
    assert resp.total_evaluated == 1
    assert resp.evaluations[0].overall_status == "ELIGIBLE"


# Scenario 11 (DB level): fee summaries come only from verified current
# schedules; no fee data means no entry (never invented), and a schedule
# with no components yields total_amount None (never zero).
def test_fetch_fee_summaries_verified_only(cg_repo):
    by_offering, by_institution = cg_repo.fetch_fee_summaries(
        [_uid(_ALPHA), _uid(_BETA), _uid(_GAMMA), _uid(_DELTA)]
    )
    cs_fee = by_offering[_uid(1301)]
    assert cs_fee.total_amount == 100000.0
    assert cs_fee.tuition_amount == 90000.0
    assert cs_fee.currency == "PKR"
    assert cs_fee.billing_basis == "per_semester"
    assert by_institution[_uid(_BETA)].total_amount == 200000.0
    # Gamma has no fee data at all: no entry anywhere.
    assert _uid(_GAMMA) not in by_institution
    assert all(f is not None for f in by_offering.values())
    # Delta's schedule has no components: present, but total is None.
    assert by_institution[_uid(_DELTA)].total_amount is None


def test_fetch_scholarship_counts(cg_repo):
    counts = cg_repo.fetch_scholarship_counts(
        [_uid(_ALPHA), _uid(_BETA), _uid(_GAMMA), _uid(_DELTA)]
    )
    assert counts == {_uid(_ALPHA): 2, _uid(_GAMMA): 1}


def test_second_selected_city_allowed_without_relocation():
    profile = _base_profile(preferred_city="Multan", preferred_cities=["Multan", "Lahore"],
                            willing_to_relocate=False)
    cand = _make_candidate(1, name="Lahore University")
    result = RecommendationService().recommend(profile, [cand], {cand.institution_id: [_make_rule(1)]})
    assert result.recommendations[0].institution_name == cand.institution_name


@pytest.mark.parametrize("test,expected", [
    ("NU Test", [74, None]), ("NET-Engineering", [None, 71.5]),
    ("NET", [None, None]), ("MDCAT", [None, None]), (None, [None, None]),
])
def test_bscs_route_specific_aggregate(test, expected):
    profile = _base_profile(obtained_marks=880, ssc_obtained_marks=770,
                            entry_test_name=test, entry_test_score_percent=70)
    result = RecommendationService().recommend(profile, [], {})
    assert [c.aggregate for c in result.admission_checks] == expected + [None, None]


@pytest.mark.parametrize("overrides", [
    {"result_status": "expected_marks"},
    {"ssc_obtained_marks": None, "ssc_total_marks": None},
    {"subjects": ["Physics"]},
    {"subject_group": "commerce"},
    {"qualification": "fsc_pre_med", "subject_group": "pre_medical"},
])
def test_missing_evidence_blocks_fast_aggregate(overrides):
    profile = _base_profile(entry_test_name="NU Test", **overrides)
    fast = RecommendationService().recommend(profile, [], {}).admission_checks[0]
    assert fast.aggregate is None and fast.pending


def test_bscs_floors_without_database_rules():
    from dataclasses import replace
    from app.services.bscs import FAST, NUST
    for slug, floor in [(FAST, 550), (NUST, 660)]:
        cand = replace(_make_candidate(1, name="Example"), institution_slug=slug)
        for marks in (floor - 0.01, floor):
            result = RecommendationService().recommend(_base_profile(obtained_marks=marks), [cand], {})
            if marks < floor:
                assert not result.recommendations and result.ineligible_explained
            else:
                assert result.recommendations[0].overall_status == "INSUFFICIENT_INFORMATION"
    for title in ("ADP Computer Science", "BS Software Engineering"):
        assert not RecommendationService().recommend(_base_profile(preferred_degree_query=title), [], {}).admission_checks


@pytest.mark.parametrize("name", [None, "Entry Test", "NAT", "NTS NAT-ICS"])
def test_incomplete_or_wrong_nat_variant(name):
    result = EligibilityEvaluator().evaluate(_base_profile(entry_test_name=name),
        _make_candidate(1, name="Example"), [_make_rule(1, entry_test="NTS NAT-IE")])
    assert result.overall_status == "INSUFFICIENT_INFORMATION"


@pytest.mark.parametrize("exam,math,physics,cust,giki", [
    ("CUST Admission Test", None, None, 75, None),
    ("GIKI Admission Test", 60, 60, None, 70),
    ("GIKI Admission Test", 59.99, 80, None, None),
    ("GIKI Admission Test", 90, None, None, None),
])
def test_cust_giki(exam, math, physics, cust, giki):
    profile = _base_profile(obtained_marks=880, ssc_obtained_marks=770,
                            entry_test_name=exam, entry_test_score_percent=70,
                            math_percent=math, physics_percent=physics)
    checks = RecommendationService().recommend(profile, [], {}).admission_checks
    assert [c.aggregate for c in checks] == [None, None, cust, giki]
    assert bool(checks[3].failed) == (math == 59.99)


def test_giki_math_floor_only_disqualifies_on_final_results():
    from dataclasses import replace
    from app.services.bscs import GIKI
    candidate = replace(_make_candidate(1, name="GIKI"), institution_slug=GIKI)
    for status in ["completed", "expected_marks"]:
        profile = _base_profile(result_status=status, math_percent=59, physics_percent=75)
        evaluation = EligibilityEvaluator().evaluate(profile, candidate, [])
        assert (evaluation.overall_status == "INELIGIBLE") == (status == "completed")
