"""Read-only repository for Stage 17.4.3 Career Guidance querying strictly published_* or preview_* views."""

import uuid
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.repositories.public import ALLOWED_VIEW_PREFIXES
from app.schemas.career_guidance import DegreeOptionItem
from app.services.eligibility_evaluator import CandidateRecord, EligibilityRuleRecord
from app.services.program_matcher import (
    GENERIC_DEGREE_STOPWORDS,
    extract_core_discipline,
    resolve_canonical_program,
)


class CareerGuidanceRepository:
    def __init__(self, db: Session, view_prefix: str = "published_"):
        if view_prefix not in ALLOWED_VIEW_PREFIXES:
            raise ValueError(f"Unsupported view prefix: {view_prefix}")
        self.db = db
        self._vp = view_prefix

    def list_degrees(
        self,
        *,
        q: str | None = None,
        level: str | None = None,
        limit: int = 50,
    ) -> tuple[list[DegreeOptionItem], int]:
        where = ["1=1"]
        params: dict = {"limit": limit}
        if q:
            where.append("(p.official_title ILIKE :q OR p.normalized_title ILIKE :q OR COALESCE(p.discipline_broad,'') ILIKE :q)")
            params["q"] = f"%{q.strip()}%"
        if level:
            where.append("p.level = :level")
            params["level"] = level.strip()
        w_sql = " AND ".join(where)

        total = self.db.execute(
            text(f"""
            SELECT COUNT(*) FROM (
                SELECT p.normalized_title, p.level
                FROM {self._vp}programs p
                WHERE {w_sql}
                GROUP BY p.normalized_title, p.level
            ) sub
            """),
            params,
        ).scalar_one()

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
            ORDER BY offering_count DESC, program_title ASC
            LIMIT :limit
            """),
            params,
        ).mappings().all()

        items = [
            DegreeOptionItem(
                program_title=r["program_title"],
                normalized_title=r["normalized_title"],
                discipline_broad=r["discipline_broad"],
                level=r["level"],
                offering_count=int(r["offering_count"] or 0),
            )
            for r in rows
        ]
        return items, int(total)

    def fetch_candidates_and_rules(
        self,
        *,
        degree_query: str,
        level: str = "undergraduate",
        limit: int = 1000,
    ) -> tuple[list[CandidateRecord], dict[uuid.UUID, list[EligibilityRuleRecord]]]:
        q_clean = degree_query.strip()
        canonical = resolve_canonical_program(q_clean)
        params: dict = {"level": level, "limit": limit}
        clauses: list[str] = []

        if canonical is not None:
            for idx, alias in enumerate(canonical.approved_aliases):
                key = f"alias_{idx}"
                params[key] = f"%{alias}%"
                clauses.append(f"p.official_title ILIKE :{key} OR p.normalized_title ILIKE :{key}")
        else:
            core = extract_core_discipline(q_clean)
            meaningful = [t for t in core.split() if t not in GENERIC_DEGREE_STOPWORDS and len(t) >= 2]
            if not meaningful:
                return [], {}
            params["core"] = f"%{core}%"
            clauses.append("p.official_title ILIKE :core OR p.normalized_title ILIKE :core")

        match_sql = " OR ".join(clauses)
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
            WHERE p.level = :level
              AND ({match_sql})
            ORDER BY i.canonical_name ASC, p.official_title ASC
            LIMIT :limit
            """),
            params,
        ).mappings().all()

        candidates = [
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
            )
            for r in rows
        ]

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

        return candidates, rules_by_inst
