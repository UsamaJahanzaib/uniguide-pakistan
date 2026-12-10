"""Read-only repository for Stage 17.4.3 Career Guidance querying strictly published_* or preview_* views.

v2 notes
--------
- Degree discovery is query-layer only: junk titles are excluded here, never
  deleted/unpublished, and near-identical titles are grouped in Python by a
  derived canonical key (award + core discipline) while official titles are
  preserved. Structured-criteria population and junk quarantine in the
  database are governed data work and out of scope here.
- Search is tokenised with word boundaries ("AI" must not match "chain" or
  "dairy") plus a small explicit alias map; see services/career_discovery.
- ``fetch_candidates_and_rules`` caps at 2000 rows and reports truncation
  instead of silently dropping candidates past a 1000-row cap.
"""

import re
import uuid
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.repositories.public import ALLOWED_VIEW_PREFIXES, _escape_like
from app.schemas.career_guidance import DegreeCategoryItem, DegreeOptionItem, FeeSummary
from app.services.career_discovery import (
    CATEGORY_LABELS,
    JUNK_TITLE_PATTERNS,
    canonical_degree_key,
    derive_category,
    expand_search_tokens,
)
from app.services.eligibility_evaluator import CandidateRecord, EligibilityRuleRecord
from app.services.program_matcher import (
    GENERIC_DEGREE_STOPWORDS,
    extract_core_discipline,
    resolve_canonical_program,
)

CANDIDATE_FETCH_LIMIT = 2000


def _escape_regex(value: str) -> str:
    """Escape a literal token for a PostgreSQL ~* pattern."""
    return re.sub(r"([\\.*+?()\[\]{}^$|])", r"\\\1", value)


def _junk_sql(column: str) -> str:
    """SQL fragment excluding clear junk titles (fee/merit/prospectus artefacts)."""
    return " AND ".join(
        f"lower({column}) NOT LIKE '%{p}%'" for p in JUNK_TITLE_PATTERNS
    )


class CareerGuidanceRepository:
    def __init__(self, db: Session, view_prefix: str = "published_"):
        if view_prefix not in ALLOWED_VIEW_PREFIXES:
            raise ValueError(f"Unsupported view prefix: {view_prefix}")
        self.db = db
        self._vp = view_prefix

    # -- degree discovery -------------------------------------------------

    def _fetch_degree_groups(
        self,
        *,
        q: str | None = None,
        level: str | None = None,
    ) -> list[dict]:
        """Raw (normalized_title, level) groups from the catalog, junk excluded.

        No LIMIT/OFFSET here: grouping by canonical key happens in Python,
        so paging must apply after grouping (see list_degrees).
        """
        where = [f"({_junk_sql('p.official_title')})"]
        params: dict = {}
        if q and q.strip():
            tokens = expand_search_tokens(q)
            for i, token in enumerate(tokens):
                # Word-boundary regex: "ai" matches the word AI, never the
                # "ai" inside "chain" or "dairy". Tokens are user input, so
                # they are regex-escaped and bound as parameters. A trailing
                # optional "s" covers singular/plural ("science"/"sciences",
                # "law"/"laws"), and award tokens match their variants
                # ("bs" also matches "BSc").
                escaped = _escape_regex(token)
                if token.lower() in ("bs", "bsc", "be"):
                    pattern = rf"\y{escaped}\w*\y"
                else:
                    pattern = rf"\y{escaped}(s)?\y"
                params[f"rx{i}"] = pattern
                where.append(
                    f"(p.official_title ~* :rx{i} OR p.normalized_title ~* :rx{i} "
                    f"OR COALESCE(p.discipline_broad, '') ~* :rx{i})"
                )
        if level and level != "all":
            where.append("p.level = :level")
            params["level"] = level.strip()
        w_sql = " AND ".join(where)
        rows = self.db.execute(
            text(f"""
            SELECT MIN(p.official_title) AS program_title,
                   p.normalized_title,
                   MIN(p.discipline_broad) AS discipline_broad,
                   p.level,
                   COUNT(DISTINCT po.offering_id) AS offering_count
            FROM {self._vp}programs p
            LEFT JOIN {self._vp}program_offerings po ON po.program_id = p.program_id
            WHERE {w_sql}
            GROUP BY p.normalized_title, p.level
            """),
            params,
        ).mappings().all()
        return [dict(r) for r in rows]

    @staticmethod
    def _group_degree_rows(rows: list[dict]) -> list[DegreeOptionItem]:
        """Group raw title groups by derived canonical key (award + core).

        Representative = most-offered official title (ties: title ASC).
        offering_count is summed; variant_count counts merged title groups.
        """
        grouped: dict[tuple[str, str], list[dict]] = {}
        for row in rows:
            key = (canonical_degree_key(row["program_title"] or ""), row["level"])
            grouped.setdefault(key, []).append(row)
        items: list[DegreeOptionItem] = []
        for (key, level), variants in grouped.items():
            rep = sorted(
                variants,
                key=lambda r: (-int(r["offering_count"] or 0), r["program_title"] or ""),
            )[0]
            items.append(
                DegreeOptionItem(
                    program_title=rep["program_title"],
                    normalized_title=rep["normalized_title"],
                    discipline_broad=rep["discipline_broad"],
                    level=level,
                    offering_count=sum(int(r["offering_count"] or 0) for r in variants),
                    variant_count=len(variants),
                )
            )
        return items

    def list_degrees(
        self,
        *,
        q: str | None = None,
        level: str | None = None,
        limit: int = 50,
        offset: int = 0,
        category: str | None = None,
    ) -> tuple[list[DegreeOptionItem], int]:
        rows = self._fetch_degree_groups(q=q, level=level)
        items = self._group_degree_rows(rows)
        if category:
            items = [
                it
                for it in items
                if derive_category(it.program_title, it.discipline_broad) == category
            ]
        if q and q.strip():
            # Relevance first: exact core-discipline match, then offering
            # count, then title. "BSCS" (expanded to computer science) ranks
            # the CS groups above partial matches.
            query_key = canonical_degree_key(" ".join(expand_search_tokens(q)))
            query_award, _, query_core = query_key.partition("|")

            def _relevance(item: DegreeOptionItem) -> int:
                item_key = canonical_degree_key(item.program_title)
                item_award, _, core = item_key.partition("|")
                if core == query_core:
                    # Award-only queries (e.g. MBBS) have an empty core;
                    # they only rank first when the award matches too.
                    if query_core or item_award == query_award:
                        return 0
                if query_core and (query_core in core or core in query_core):
                    return 1
                return 2

            items.sort(
                key=lambda it: (_relevance(it), -it.offering_count, it.program_title)
            )
        else:
            items.sort(key=lambda it: (-it.offering_count, it.program_title))
        total = len(items)
        return items[offset:offset + limit], total

    def list_degree_categories(self) -> tuple[list[DegreeCategoryItem], int]:
        """Derived categories with counts; non-empty categories only.

        Counts are distinct degree groups (after canonical grouping) in that
        category, across all levels.
        """
        rows = self._fetch_degree_groups(q=None, level="all")
        items = self._group_degree_rows(rows)
        counts: dict[str, int] = {}
        for item in items:
            key = derive_category(item.program_title, item.discipline_broad)
            if key:
                counts[key] = counts.get(key, 0) + 1
        categories = [
            DegreeCategoryItem(key=key, label=CATEGORY_LABELS[key], count=count)
            for key, count in sorted(counts.items(), key=lambda kv: (-kv[1], CATEGORY_LABELS[kv[0]]))
        ]
        return categories, len(items)

    # -- candidates, rules, fees, scholarships ----------------------------

    def fetch_candidates_and_rules(
        self,
        *,
        degree_query: str | None,
        level: str = "all",
        limit: int = CANDIDATE_FETCH_LIMIT,
        alternative_degree_queries: list[str] | None = None,
    ) -> tuple[list[CandidateRecord], dict[uuid.UUID, list[EligibilityRuleRecord]], bool]:
        """Fetch candidates for the primary query plus (optionally) up to 3
        alternative degree queries. Returns (candidates, rules_by_inst,
        candidates_truncated). ``candidates_truncated`` is True when the
        fetch cap bound on any query, so callers can say so instead of
        silently dropping candidates."""
        queries: list[tuple[str, bool]] = []
        if degree_query and degree_query.strip():
            queries.append((degree_query.strip(), False))
        for alt in alternative_degree_queries or []:
            if alt and alt.strip() and all(alt.strip() != q for q, _ in queries):
                queries.append((alt.strip(), True))
        if not queries:
            return [], {}, False

        candidates: list[CandidateRecord] = []
        seen: set[tuple[uuid.UUID, uuid.UUID, uuid.UUID | None]] = set()
        truncated = False
        for query, is_alt in queries:
            rows, hit_cap = self._fetch_candidates_for_query(
                query, level=level, limit=limit
            )
            truncated = truncated or hit_cap
            for r in rows:
                dedup_key = (r["institution_id"], r["program_id"], r["offering_id"])
                if dedup_key in seen:
                    continue
                seen.add(dedup_key)
                candidates.append(
                    CandidateRecord(
                        institution_id=r["institution_id"],
                        institution_name=r["institution_name"],
                        institution_slug=r["institution_slug"],
                        sector=r["sector"],
                        province_territory=r["campus_province_territory"] or "",
                        city=r["campus_city"],
                        program_id=r["program_id"],
                        program_title=r["program_title"],
                        normalized_title=r["normalized_title"],
                        discipline_broad=r["discipline_broad"],
                        level=r["level"],
                        offering_id=r["offering_id"],
                        campus_id=r["campus_id"],
                        campus_name=r["campus_name"],
                        is_campus_unresolved=bool(r["is_campus_unresolved"]),
                        admission_status=r["admission_status"],
                        has_classification_caveat=bool(r["has_classification_caveat"]),
                        mode=r["mode"],
                        source_query=query,
                        is_alternative=is_alt,
                    )
                )

        inst_ids = list({c.institution_id for c in candidates})
        rules_by_inst: dict[uuid.UUID, list[EligibilityRuleRecord]] = {}
        if inst_ids:
            rule_rows = self.db.execute(
                text(f"""
                SELECT rule_id, institution_id, offering_id, scope_type, academic_session,
                       applicant_qualification, minimum_marks_percent, minimum_grade,
                       entry_test_name, entry_test_minimum, entry_test_weight_percent,
                       official_wording, structured_criteria, source_url, retrieved_at
                FROM {self._vp}eligibility_rules
                WHERE institution_id = ANY(:inst_ids)
                """),
                {"inst_ids": inst_ids},
            ).mappings().all()

            for rr in rule_rows:
                rec = EligibilityRuleRecord(
                    rule_id=rr["rule_id"],
                    institution_id=rr["institution_id"],
                    offering_id=rr["offering_id"],
                    scope_type=rr["scope_type"],
                    academic_session=rr["academic_session"],
                    applicant_qualification=rr["applicant_qualification"],
                    minimum_marks_percent=float(rr["minimum_marks_percent"]) if rr["minimum_marks_percent"] is not None else None,
                    minimum_grade=rr["minimum_grade"],
                    entry_test_name=rr["entry_test_name"],
                    entry_test_minimum=float(rr["entry_test_minimum"]) if rr["entry_test_minimum"] is not None else None,
                    entry_test_weight_percent=float(rr["entry_test_weight_percent"]) if rr["entry_test_weight_percent"] is not None else None,
                    official_wording=rr["official_wording"],
                    structured_criteria=rr["structured_criteria"],
                    source_url=rr["source_url"],
                    retrieved_at=rr["retrieved_at"],
                )
                rules_by_inst.setdefault(rr["institution_id"], []).append(rec)

        return candidates, rules_by_inst, truncated

    def _fetch_candidates_for_query(
        self,
        query: str,
        *,
        level: str,
        limit: int,
    ) -> tuple[list[dict], bool]:
        canonical = resolve_canonical_program(query)
        params: dict = {"limit": limit + 1}  # +1 probes whether the cap binds
        clauses: list[str] = []

        if canonical is not None:
            for idx, alias in enumerate(canonical.approved_aliases):
                key = f"alias_{idx}"
                params[key] = f"%{_escape_like(alias)}%"
                clauses.append(f"p.official_title ILIKE :{key} OR p.normalized_title ILIKE :{key}")
            match_sql = "(" + " OR ".join(clauses) + ")"
        else:
            # Tokenised core-discipline fetch: every meaningful token must
            # match the title (aliases expanded, e.g. AI -> artificial +
            # intelligence). The strict matcher in the service is the gate;
            # the fetch only narrows the pool.
            core = extract_core_discipline(query)
            tokens = [
                t
                for t in expand_search_tokens(core)
                if t.lower() not in GENERIC_DEGREE_STOPWORDS and len(t) >= 2
            ]
            if not tokens:
                return [], False
            token_clauses: list[str] = []
            for idx, token in enumerate(tokens):
                key = f"tok_{idx}"
                params[key] = f"%{_escape_like(token)}%"
                token_clauses.append(
                    f"(p.official_title ILIKE :{key} OR p.normalized_title ILIKE :{key})"
                )
            match_sql = "(" + " AND ".join(token_clauses) + ")"

        where = [f"({_junk_sql('p.official_title')})", match_sql]
        if level and level != "all":
            where.append("p.level = :level")
            params["level"] = level.strip()
        w_sql = " AND ".join(where)
        rows = self.db.execute(
            text(f"""
            SELECT i.institution_id,
                   i.canonical_name AS institution_name,
                   i.slug AS institution_slug,
                   i.sector,
                   CASE WHEN po.campus_id IS NOT NULL AND COALESCE(po.is_campus_unresolved, FALSE) = FALSE
                        THEN c.province_territory ELSE NULL END AS campus_province_territory,
                   CASE WHEN po.campus_id IS NOT NULL AND COALESCE(po.is_campus_unresolved, FALSE) = FALSE
                        THEN c.city ELSE NULL END AS campus_city,
                   i.has_classification_caveat,
                   p.program_id,
                   p.official_title AS program_title,
                   p.normalized_title,
                   p.discipline_broad,
                   p.level,
                   po.offering_id,
                   po.campus_id,
                   c.official_name AS campus_name,
                   COALESCE(po.is_campus_unresolved, TRUE) AS is_campus_unresolved,
                   COALESCE(po.mode, p.mode) AS mode,
                   (
                       SELECT ac.effective_admission_state
                       FROM {self._vp}current_admissions ac
                       WHERE ac.institution_id = i.institution_id
                       ORDER BY ac.application_deadline_date DESC NULLS LAST
                       LIMIT 1
                   ) AS admission_status
            FROM {self._vp}programs p
            JOIN {self._vp}institutions i ON i.institution_id = p.institution_id
            LEFT JOIN {self._vp}program_offerings po ON po.program_id = p.program_id
            LEFT JOIN {self._vp}campuses c ON c.campus_id = po.campus_id
            WHERE {w_sql}
            ORDER BY i.canonical_name ASC, p.official_title ASC
            LIMIT :limit
            """),
            params,
        ).mappings().all()
        rows = [dict(r) for r in rows]
        hit_cap = len(rows) > limit
        return rows[:limit], hit_cap

    def fetch_fee_summaries(
        self,
        institution_ids: list[uuid.UUID],
    ) -> tuple[dict[uuid.UUID, FeeSummary], dict[uuid.UUID, FeeSummary]]:
        """Verified current fee summaries, from published current_fee_schedules.

        Returns (by_offering, by_institution). Preference: the offering-linked
        schedule for that offering, else the institution-level schedule;
        latest session first. A schedule with no components yields
        total_amount=None (never zero). No fee data -> no entry at all.
        """
        if not institution_ids:
            return {}, {}
        rows = self.db.execute(
            text(f"""
            SELECT f.schedule_id, f.institution_id, f.offering_id,
                   f.academic_session, f.session_end_year, f.currency,
                   f.billing_basis, f.source_url,
                   COUNT(fc.component_id) AS ncomp,
                   COALESCE(SUM(fc.amount), 0) AS total_amount,
                   COALESCE(SUM(CASE WHEN fc.component_type ILIKE '%tuition%'
                                     THEN fc.amount ELSE 0 END), 0) AS tuition_amount,
                   BOOL_OR(fc.component_type ILIKE '%tuition%') AS has_tuition
            FROM {self._vp}current_fee_schedules f
            LEFT JOIN {self._vp}fee_components fc ON fc.schedule_id = f.schedule_id
            WHERE f.institution_id = ANY(:inst_ids)
            GROUP BY f.schedule_id, f.institution_id, f.offering_id,
                     f.academic_session, f.session_end_year, f.currency,
                     f.billing_basis, f.source_url
            ORDER BY f.session_end_year DESC NULLS LAST, f.schedule_id ASC
            """),
            {"inst_ids": list(institution_ids)},
        ).mappings().all()
        by_offering: dict[uuid.UUID, FeeSummary] = {}
        by_institution: dict[uuid.UUID, FeeSummary] = {}
        for r in rows:
            summary = FeeSummary(
                schedule_id=r["schedule_id"],
                academic_session=r["academic_session"],
                currency=r["currency"],
                billing_basis=r["billing_basis"],
                total_amount=float(r["total_amount"]) if int(r["ncomp"] or 0) > 0 else None,
                tuition_amount=float(r["tuition_amount"]) if r["has_tuition"] else None,
                source_url=r["source_url"],
                is_current=True,
            )
            if r["offering_id"] is not None:
                by_offering.setdefault(r["offering_id"], summary)
            else:
                by_institution.setdefault(r["institution_id"], summary)
        return by_offering, by_institution

    def fetch_scholarship_counts(
        self,
        institution_ids: list[uuid.UUID],
    ) -> dict[uuid.UUID, int]:
        """Count of published scholarships per institution (0 if none)."""
        if not institution_ids:
            return {}
        rows = self.db.execute(
            text(f"""
            SELECT institution_id, COUNT(*) AS cnt
            FROM {self._vp}scholarships
            WHERE institution_id = ANY(:inst_ids)
            GROUP BY institution_id
            """),
            {"inst_ids": list(institution_ids)},
        ).mappings().all()
        return {r["institution_id"]: int(r["cnt"]) for r in rows}
