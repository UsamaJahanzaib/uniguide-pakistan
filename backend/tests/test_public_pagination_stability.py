"""Regression tests for paginated public endpoints: deterministic ordering.

Covers the production defect found by the national baseline audit (2026-12-08):
`list_fees` and `list_programs` ordered by non-unique columns only
(session_end_year / official_title), so paginating them returned duplicate
rows and silently omitted others. A bulk pull of the live API collected 786
fee rows but only 612 unique schedule_ids, and 6,975 program rows but only
6,933 unique program_ids.

Fix: every paginated ORDER BY in `app/repositories/public.py` ends with the
row's unique id as a tiebreaker, making the order total and every page
disjoint. These tests insert rows that all share the same primary sort key
and assert that paging through them returns every row exactly once, in a
stable order, and that the primary sort still dominates (different years
stay year-descending).

Like the search tests, these run against a real PostgreSQL instance: the
database URL defaults to the repo's dev-test Postgres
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
                retrieved_at TIMESTAMPTZ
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
                official_title TEXT NOT NULL,
                normalized_title TEXT,
                award_title TEXT,
                discipline_broad TEXT,
                discipline_specific TEXT,
                level TEXT,
                mode TEXT,
                duration_years NUMERIC,
                credit_hours NUMERIC,
                official_program_url TEXT,
                retrieved_at TIMESTAMPTZ
            )
            """
        )
    )
    conn.execute(
        text(
            """
            CREATE TEMPORARY TABLE published_current_fee_schedules (
                schedule_id UUID PRIMARY KEY,
                institution_id UUID NOT NULL,
                offering_id UUID,
                academic_session TEXT,
                session_start_year INTEGER,
                session_end_year INTEGER,
                applicant_category TEXT,
                currency TEXT,
                billing_basis TEXT,
                source_url TEXT,
                verification_status TEXT,
                retrieved_at TIMESTAMPTZ
            )
            """
        )
    )
    conn.execute(
        text(
            """
            CREATE TEMPORARY TABLE published_fee_components (
                component_id UUID PRIMARY KEY,
                schedule_id UUID NOT NULL,
                component_type TEXT,
                amount NUMERIC,
                currency TEXT,
                is_refundable BOOLEAN
            )
            """
        )
    )
    conn.execute(
        text(
            """
            CREATE TEMPORARY TABLE published_scholarships (
                scholarship_id UUID PRIMARY KEY,
                institution_id UUID NOT NULL,
                name TEXT NOT NULL,
                scholarship_type TEXT,
                description TEXT,
                coverage_description TEXT,
                is_ongoing BOOLEAN,
                availability_status TEXT,
                requires_portal_deadline_verification BOOLEAN,
                source_url TEXT,
                retrieved_at TIMESTAMPTZ
            )
            """
        )
    )

    # One institution; 7 programs sharing one title, 7 fees sharing one
    # session year, 5 scholarships sharing one name, 4 institutions sharing
    # one canonical name. Identical primary sort keys are the whole point:
    # without the id tiebreaker, Postgres may order ties differently on
    # each page and the pagination breaks.
    conn.execute(
        text(
            """
            INSERT INTO published_institutions
                (institution_id, canonical_name, official_name_as_published,
                 slug, sector, province_territory, city)
            VALUES (:iid, 'Test University', 'Test University',
                    'test-university', 'public', 'Punjab', 'Lahore')
            """
        ),
        {"iid": _uid(1)},
    )
    for n in range(2, 6):
        conn.execute(
            text(
                """
                INSERT INTO published_institutions
                    (institution_id, canonical_name, official_name_as_published,
                     slug, sector, province_territory, city)
                VALUES (:iid, 'Same Name University', 'Same Name University',
                        :slug, 'public', 'Punjab', 'Lahore')
                """
            ),
            {"iid": _uid(n), "slug": f"same-name-university-{n}"},
        )
    for n in range(10, 17):
        conn.execute(
            text(
                """
                INSERT INTO published_programs
                    (program_id, institution_id, official_title,
                     normalized_title, level, mode)
                VALUES (:pid, :iid, 'BS Computer Science',
                        'bs computer science', 'undergraduate', 'full_time')
                """
            ),
            {"pid": _uid(n), "iid": _uid(1)},
        )
    for n in range(20, 27):
        conn.execute(
            text(
                """
                INSERT INTO published_current_fee_schedules
                    (schedule_id, institution_id, academic_session,
                     session_start_year, session_end_year,
                     applicant_category, currency, billing_basis)
                VALUES (:sid, :iid, 'Fall 2026', 2026, 2026,
                        'Pakistani Regular', 'PKR', 'per_semester')
                """
            ),
            {"sid": _uid(n), "iid": _uid(1)},
        )
        conn.execute(
            text(
                """
                INSERT INTO published_fee_components
                    (component_id, schedule_id, component_type, amount,
                     currency, is_refundable)
                VALUES (:cid, :sid, 'tuition', 100000, 'PKR', FALSE)
                """
            ),
            {"cid": _uid(n + 100), "sid": _uid(n)},
        )
    for n in range(30, 35):
        conn.execute(
            text(
                """
                INSERT INTO published_scholarships
                    (scholarship_id, institution_id, name, scholarship_type,
                     availability_status, requires_portal_deadline_verification)
                VALUES (:sid, :iid, 'Merit Scholarship', 'merit',
                        'unknown', FALSE)
                """
            ),
            {"sid": _uid(n), "iid": _uid(1)},
        )
    session = Session(bind=conn)
    yield PublicRepository(session)
    session.close()
    conn.close()


def _page_all(fn, page_size):
    """Page through `fn(page, page_size)` and collect ids in order."""
    seen = []
    page = 1
    total = None
    while True:
        items, total = fn(page=page, page_size=page_size)
        if not items:
            break
        seen.extend(items)
        page += 1
        if page > 20:  # safety valve; fixtures are tiny
            break
    return seen, total


def test_programs_pagination_returns_every_row_once(repo):
    ids, total = _page_all(
        lambda page, page_size: (
            [p.program_id for p in repo.list_programs(page=page, page_size=page_size)[0]],
            repo.list_programs(page=page, page_size=page_size)[1],
        ),
        page_size=3,
    )
    assert total == 7
    assert len(ids) == 7
    assert len(set(ids)) == 7  # no duplicates, nothing omitted
    assert set(ids) == {_uid(n) for n in range(10, 17)}


def test_programs_page_order_is_stable_across_repeats(repo):
    first, _ = repo.list_programs(page=1, page_size=3)
    second, _ = repo.list_programs(page=1, page_size=3)
    assert [p.program_id for p in first] == [p.program_id for p in second]


def test_fees_pagination_returns_every_row_once(repo):
    ids, total = _page_all(
        lambda page, page_size: (
            [f.schedule_id for f in repo.list_fees(page=page, page_size=page_size)[0]],
            repo.list_fees(page=page, page_size=page_size)[1],
        ),
        page_size=3,
    )
    assert total == 7
    assert len(ids) == 7
    assert len(set(ids)) == 7
    assert set(ids) == {_uid(n) for n in range(20, 27)}


def test_fees_primary_sort_still_dominates(repo):
    # A later year must still come first, even with the tiebreaker present.
    repo.db.execute(
        text(
            """
            INSERT INTO published_current_fee_schedules
                (schedule_id, institution_id, academic_session,
                 session_start_year, session_end_year,
                 applicant_category, currency, billing_basis)
            VALUES (:sid, :iid, 'Fall 2027', 2027, 2027,
                    'Pakistani Regular', 'PKR', 'per_semester')
            """
        ),
        {"sid": _uid(99), "iid": _uid(1)},
    )
    items, total = repo.list_fees(page=1, page_size=3)
    assert total == 8
    assert items[0].schedule_id == _uid(99)
    assert items[0].session_end_year == 2027
    repo.db.execute(
        text("DELETE FROM published_current_fee_schedules WHERE schedule_id = :sid"),
        {"sid": _uid(99)},
    )


def test_scholarships_pagination_returns_every_row_once(repo):
    ids, total = _page_all(
        lambda page, page_size: (
            [s.scholarship_id for s in repo.list_scholarships(page=page, page_size=page_size)[0]],
            repo.list_scholarships(page=page, page_size=page_size)[1],
        ),
        page_size=2,
    )
    assert total == 5
    assert len(ids) == 5
    assert len(set(ids)) == 5
    assert set(ids) == {_uid(n) for n in range(30, 35)}


def test_universities_pagination_returns_every_row_once(repo):
    ids, total = _page_all(
        lambda page, page_size: (
            [u.institution_id for u in repo.list_universities(page=page, page_size=page_size)[0]],
            repo.list_universities(page=page, page_size=page_size)[1],
        ),
        page_size=2,
    )
    assert total == 5
    assert len(ids) == 5
    assert len(set(ids)) == 5
    assert set(ids) == {_uid(n) for n in range(1, 6)}
