"""Regression tests for university directory search: acronym + token matching.

Covers the reported production bug where searching "NUML" (or the full name
plus city, e.g. "National University of Modern Languages Islamabad")
returned zero results even though the institution is published.

The search uses PostgreSQL ILIKE / regexp, which SQLite cannot emulate, so
these tests run against a real PostgreSQL instance. The database URL
defaults to the repo's dev-test Postgres
(postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_test_6b) and can
be overridden with UNIGUIDE_TEST_DATABASE_URL. All fixtures live in
TEMPORARY tables bound to the test session only, so no real data is touched
and nothing is left behind.
"""

import os
import uuid

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.repositories.public import PublicRepository

TEST_DATABASE_URL = os.environ.get(
    "UNIGUIDE_TEST_DATABASE_URL",
    "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_test_6b",
)


def _uid(n: int) -> uuid.UUID:
    return uuid.UUID(f"00000000-0000-0000-0000-{n:012d}")


# (canonical_name, short_name, slug, sector, province, city)
FIXTURES = [
    ("National University of Modern Languages", None, "national-university-of-modern-languages", "public", "ICT", "Islamabad"),
    ("Lahore University of Management Sciences", None, "lahore-university-of-management-sciences", "private", "Punjab", "Lahore"),
    ("Abasyn University", None, "abasyn-university", "private", "Khyber_Pakhtunkhwa", "Peshawar"),
    ("Lahore College for Women University", None, "lahore-college-for-women-university", "public", "Punjab", "Lahore"),
    ("University of Engineering & Technology, Lahore", None, "university-of-engineering-and-technology-lahore", "public", "Punjab", "Lahore"),
    ("Chenab University of Science & Technology, Rahim Yar Khan", "CUST-RYK", "chenab-university-of-science-and-technology-rahim-yar-khan", "private", "Punjab", "Rahim Yar Khan"),
]


@pytest.fixture(scope="module")
def repo():
    engine = create_engine(TEST_DATABASE_URL)
    conn = engine.connect()
    # TEMPORARY tables shadow any permanent view/table of the same name for
    # this connection only; nothing permanent is created, altered, or dropped.
    conn.execute(
        text(
            """
            CREATE TEMPORARY TABLE published_institutions (
                institution_id UUID PRIMARY KEY,
                canonical_name TEXT NOT NULL,
                official_name_as_published TEXT NOT NULL,
                short_name TEXT,
                slug TEXT NOT NULL,
                sector TEXT NOT NULL,
                institution_type TEXT NOT NULL DEFAULT 'university',
                has_classification_caveat BOOLEAN NOT NULL DEFAULT FALSE,
                province_territory TEXT,
                city TEXT,
                official_website_url TEXT,
                detail_source_url TEXT,
                retrieved_at TIMESTAMPTZ,
                chartered_by TEXT,
                operational_status TEXT NOT NULL DEFAULT 'active',
                verification_status TEXT NOT NULL DEFAULT 'official_listed'
            )
            """
        )
    )
    conn.execute(
        text(
            """
            CREATE TEMPORARY TABLE published_campuses (
                campus_id UUID PRIMARY KEY,
                institution_id UUID NOT NULL,
                official_name TEXT NOT NULL,
                normalized_name TEXT,
                campus_type TEXT,
                campus_record_origin TEXT,
                province_territory TEXT,
                city TEXT,
                hec_recognition_status TEXT,
                operational_status TEXT,
                is_main_campus BOOLEAN NOT NULL DEFAULT FALSE,
                publication_campus_label TEXT
            )
            """
        )
    )
    conn.execute(
        text(
            """
            CREATE TEMPORARY TABLE published_programs (
                program_id UUID PRIMARY KEY,
                institution_id UUID NOT NULL,
                level TEXT
            )
            """
        )
    )
    for i, (name, short, slug, sector, province, city) in enumerate(FIXTURES, start=1):
        conn.execute(
            text(
                """
                INSERT INTO published_institutions
                    (institution_id, canonical_name, official_name_as_published,
                     short_name, slug, sector, province_territory, city)
                VALUES (:iid, :name, :name, :short, :slug, :sector, :province, :city)
                """
            ),
            {
                "iid": _uid(i),
                "name": name,
                "short": short,
                "slug": slug,
                "sector": sector,
                "province": province,
                "city": city,
            },
        )
    conn.commit()
    session = Session(bind=conn)
    try:
        yield PublicRepository(session)
    finally:
        session.close()
        conn.close()
        engine.dispose()


def _names(items):
    return [i.canonical_name for i in items]


def test_numl_acronym_returns_exactly_one(repo):
    items, total = repo.list_universities(q="NUML")
    assert total == 1
    assert _names(items) == ["National University of Modern Languages"]


def test_lums_acronym_returns_lums(repo):
    items, total = repo.list_universities(q="LUMS")
    assert total == 1
    assert _names(items) == ["Lahore University of Management Sciences"]


def test_lowercase_acronym_is_case_insensitive(repo):
    items, total = repo.list_universities(q="numl")
    assert total == 1
    assert _names(items) == ["National University of Modern Languages"]


def test_full_name_plus_city_returns_numl(repo):
    items, total = repo.list_universities(q="National University of Modern Languages Islamabad")
    assert total == 1
    assert _names(items) == ["National University of Modern Languages"]


def test_repeated_whitespace_in_query(repo):
    items, total = repo.list_universities(q="National   University   of   Modern   Languages")
    assert total == 1
    assert _names(items) == ["National University of Modern Languages"]


def test_partial_name_still_works(repo):
    items, total = repo.list_universities(q="Modern Languages")
    assert total == 1
    assert _names(items) == ["National University of Modern Languages"]

    items, total = repo.list_universities(q="Abasyn")
    assert total == 1
    assert _names(items) == ["Abasyn University"]


def test_city_token_matches(repo):
    # "Lahore" is a city token: LUMS, Lahore College, and UET Lahore.
    items, total = repo.list_universities(q="Lahore")
    assert total == 3
    assert set(_names(items)) == {
        "Lahore University of Management Sciences",
        "Lahore College for Women University",
        "University of Engineering & Technology, Lahore",
    }


def test_short_name_search(repo):
    items, total = repo.list_universities(q="CUST-RYK")
    assert total == 1
    assert _names(items) == ["Chenab University of Science & Technology, Rahim Yar Khan"]

    items, total = repo.list_universities(q="CUST")
    assert total == 1


def test_acronym_prefix_uet(repo):
    # Initials of "University of Engineering & Technology, Lahore" are UETL;
    # the acronym "UET" matches as a prefix of those initials.
    items, total = repo.list_universities(q="UET")
    assert total == 1
    assert _names(items) == ["University of Engineering & Technology, Lahore"]


def test_empty_and_whitespace_query_returns_all(repo):
    for q in (None, "", "   "):
        items, total = repo.list_universities(q=q)
        assert total == len(FIXTURES)
        assert len(items) == len(FIXTURES)


def test_filters_combine_with_search(repo):
    items, total = repo.list_universities(q="University", sector="public")
    assert total == 3
    assert set(_names(items)) == {
        "National University of Modern Languages",
        "Lahore College for Women University",
        "University of Engineering & Technology, Lahore",
    }

    items, total = repo.list_universities(q="Lahore", sector="private")
    assert total == 1
    assert _names(items) == ["Lahore University of Management Sciences"]

    items, total = repo.list_universities(q="Lahore", city="Lahore")
    assert total == 3


def test_pagination_totals(repo):
    items, total = repo.list_universities(q="University", page=1, page_size=2)
    assert total == len(FIXTURES)
    assert len(items) == 2
    items2, total2 = repo.list_universities(q="University", page=2, page_size=2)
    assert total2 == len(FIXTURES)
    assert len(items2) == 2
    assert {i.slug for i in items}.isdisjoint({i.slug for i in items2})
    # Default ordering (canonical_name ASC) is unchanged.
    all_items, _ = repo.list_universities(q="University")
    assert _names(all_items) == sorted(_names(all_items))


def test_like_wildcards_are_literal(repo):
    items, total = repo.list_universities(q="%")
    assert total == 0
    items, total = repo.list_universities(q="_")
    assert total == 0
    items, total = repo.list_universities(q="100%")
    assert total == 0


def test_single_letter_query_does_not_acronym_match_everything(repo):
    # "U" is a substring of many names, but must not match via acronyms.
    items, total = repo.list_universities(q="U")
    assert total == len(FIXTURES)
    assert all("u" in name.lower() for name in _names(items))


def test_detail_endpoint_unchanged(repo):
    detail = repo.get_university_by_slug("national-university-of-modern-languages")
    assert detail is not None
    assert detail.canonical_name == "National University of Modern Languages"
    assert detail.city == "Islamabad"
    assert detail.campuses == []
    assert detail.program_counts_by_level == {}

    assert repo.get_university_by_slug("definitely-not-a-real-slug-xyz") is None
