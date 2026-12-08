"""Read-only repository querying strictly published_* PostgreSQL views under uniguide_public_ro.

Pagination stability: every paginated ORDER BY ends with the row's unique id
as a tiebreaker. Ordering by a non-unique column alone (e.g. session year,
program title) leaves page boundaries non-deterministic, so paginating the
same query can return duplicate rows and silently omit others. The id
tiebreaker makes the order total and every page disjoint.
"""

import math
import uuid
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.common import CaveatItem, ProvenanceRef
from app.schemas.public import (
    PublicAccreditationOut,
    PublicAdmissionOut,
    PublicCampusOut,
    PublicEligibilityRuleOut,
    PublicFeeComponentOut,
    PublicFeeScheduleOut,
    PublicOfferingOut,
    PublicProgramDetail,
    PublicProgramSummary,
    PublicScholarshipOut,
    PublicUniversityDetail,
    PublicUniversitySummary,
)


def _prov(url: str | None, retrieved_at) -> ProvenanceRef:
    return ProvenanceRef(
        source_url=url,
        retrieved_at=retrieved_at,
        provenance_status="verified" if url else "source_unavailable",
    )


def _inst_caveats(has_class_caveat: bool) -> list[CaveatItem]:
    if has_class_caveat:
        return [CaveatItem(code="CLASSIFICATION_PENDING", severity="info", message="Charter classification (University vs. DAI) pending.")]
    return []


def _campus_caveats(label: str) -> list[CaveatItem]:
    if label == "documented_main_campus_parent_hec_listed":
        return [CaveatItem(code="MAIN_CAMPUS_PARENT_LISTED", severity="info", message="Main campus documented via official university website; parent institution is HEC-listed.")]
    return []


def _acc_caveats(tier: str) -> list[CaveatItem]:
    if tier == "listed_non_accredited":
        return [CaveatItem(code="LISTED_NON_ACCREDITED", severity="info", message="Listed or recognized institution/college; not equivalent to program-level accreditation.")]
    if tier == "accredited_undated_caution":
        return [CaveatItem(code="ACCREDITATION_UNDATED", severity="warning", message="Validity end date not published by regulator; do not assume permanent accreditation.")]
    if tier == "accredited_historical_bound_warning":
        return [CaveatItem(code="ACCREDITATION_HISTORICAL_BOUND", severity="warning", message="Published batch/session validity bound is prior to current date; verify renewal.")]
    if tier == "conditional_or_in_process":
        return [CaveatItem(code="ACCREDITATION_CONDITIONAL_OR_INTERIM", severity="info", message="Conditional, interim, or under-process accreditation status.")]
    return []


ALLOWED_VIEW_PREFIXES = frozenset({"published_", "preview_"})

# Derives the acronym (initials of the significant words) of canonical_name,
# e.g. "National University of Modern Languages" -> "NUML".
# Evaluated by PostgreSQL per row; the published directory is small
# (281 institutions), so this is cheap. If the directory ever grows by orders
# of magnitude, replace it with a stored acronym column and an index instead.
_ACRONYM_SQL = (
    "(SELECT string_agg(upper(substring(w, 1, 1)), '' ORDER BY n) "
    "FROM regexp_split_to_table("
    "regexp_replace(canonical_name, '[^A-Za-z0-9]+', ' ', 'g'), '\\s+') "
    "WITH ORDINALITY AS t(w, n) "
    "WHERE w <> '' AND lower(w) NOT IN ('of', 'and', 'the', 'for', 'in', 'on', 'at'))"
)


def _escape_like(value: str) -> str:
    """Escape LIKE/ILIKE wildcards so user input is matched literally."""
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _token_search_expr(param: str) -> str:
    """One search token must match the name, short name, or city."""
    return (
        f"canonical_name ILIKE :{param} OR COALESCE(short_name, '') ILIKE :{param} "
        f"OR city ILIKE :{param}"
    )


class PublicRepository:
    def __init__(self, db: Session, view_prefix: str = "published_"):
        if view_prefix not in ALLOWED_VIEW_PREFIXES:
            raise ValueError(f"Unsupported view prefix: {view_prefix}")
        self.db = db
        self._vp = view_prefix

    def list_universities(
        self,
        *,
        q: str | None = None,
        sector: str | None = None,
        province: str | None = None,
        city: str | None = None,
        institution_type: str | None = None,
        sort: str = "canonical_name",
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[PublicUniversitySummary], int]:
        where = ["1=1"]
        params: dict = {}
        if q:
            # Tokenise on whitespace (also collapses repeated whitespace, and a
            # whitespace-only query yields no tokens, i.e. no search filter).
            # Every token must match the name, short name, or city, so
            # "National University of Modern Languages Islamabad" matches the
            # institution whose city is Islamabad instead of requiring the
            # whole phrase to be a substring of the name.
            tokens = q.split()
            if len(tokens) == 1:
                token = tokens[0]
                expr = _token_search_expr("q0")
                params["q0"] = f"%{_escape_like(token)}%"
                if len(token) >= 2:
                    # Acronym match on the initials of the name (NUML, LUMS).
                    # Prefix match so "UET" also finds names whose initials
                    # continue with a city word ("... Technology, Lahore").
                    # A one-letter query would match every institution whose
                    # name starts with that letter, so it is excluded here.
                    expr += f" OR {_ACRONYM_SQL} LIKE :acronym"
                    params["acronym"] = _escape_like(token.upper()) + "%"
                where.append(f"({expr})")
            else:
                for i, token in enumerate(tokens):
                    where.append(f"({_token_search_expr(f'q{i}')})")
                    params[f"q{i}"] = f"%{_escape_like(token)}%"
        if sector:
            where.append("sector = :sector")
            params["sector"] = sector
        if province:
            where.append("province_territory = :province")
            params["province"] = province
        if city:
            where.append("city ILIKE :city")
            params["city"] = f"%{city}%"
        if institution_type:
            where.append("institution_type = :itype")
            params["itype"] = institution_type

        order_col = "city ASC NULLS LAST, canonical_name ASC, institution_id ASC" if sort == "city" else "canonical_name ASC, institution_id ASC"
        w_sql = " AND ".join(where)
        total = self.db.execute(text(f"SELECT COUNT(*) FROM {self._vp}institutions WHERE {w_sql}"), params).scalar_one()
        params["limit"] = page_size
        params["offset"] = (page - 1) * page_size
        rows = self.db.execute(
            text(f"SELECT * FROM {self._vp}institutions WHERE {w_sql} ORDER BY {order_col} LIMIT :limit OFFSET :offset"),
            params,
        ).mappings().all()

        items = [
            PublicUniversitySummary(
                institution_id=r["institution_id"],
                canonical_name=r["canonical_name"],
                official_name_as_published=r["official_name_as_published"],
                short_name=r["short_name"],
                slug=r["slug"],
                sector=r["sector"],
                institution_type=r["institution_type"],
                has_classification_caveat=r["has_classification_caveat"],
                province_territory=r["province_territory"],
                city=r["city"],
                official_website_url=r["official_website_url"],
                provenance=_prov(r["detail_source_url"], r["retrieved_at"]),
                caveats=_inst_caveats(r["has_classification_caveat"]),
            )
            for r in rows
        ]
        return items, total

    def get_university_by_slug(self, slug: str) -> PublicUniversityDetail | None:
        r = self.db.execute(
            text(f"SELECT * FROM {self._vp}institutions WHERE slug = :slug"),
            {"slug": slug},
        ).mappings().first()
        if not r:
            return None
        campuses = self.list_campuses(institution_id=r["institution_id"])
        lvl_rows = self.db.execute(
            text(f"SELECT level, COUNT(*) AS cnt FROM {self._vp}programs WHERE institution_id = :iid GROUP BY level"),
            {"iid": r["institution_id"]},
        ).all()
        return PublicUniversityDetail(
            institution_id=r["institution_id"],
            canonical_name=r["canonical_name"],
            official_name_as_published=r["official_name_as_published"],
            short_name=r["short_name"],
            slug=r["slug"],
            sector=r["sector"],
            institution_type=r["institution_type"],
            has_classification_caveat=r["has_classification_caveat"],
            province_territory=r["province_territory"],
            city=r["city"],
            official_website_url=r["official_website_url"],
            chartered_by=r["chartered_by"],
            operational_status=r["operational_status"],
            verification_status=r["verification_status"],
            campuses=campuses,
            program_counts_by_level={lvl: cnt for lvl, cnt in lvl_rows},
            provenance=_prov(r["detail_source_url"], r["retrieved_at"]),
            caveats=_inst_caveats(r["has_classification_caveat"]),
        )

    def get_university_by_id(self, institution_id: uuid.UUID) -> PublicUniversityDetail | None:
        r = self.db.execute(
            text(f"SELECT slug FROM {self._vp}institutions WHERE institution_id = :iid"),
            {"iid": institution_id},
        ).first()
        return self.get_university_by_slug(r[0]) if r else None

    def list_campuses(self, *, institution_id: uuid.UUID | None = None, recognized_only: bool = False) -> list[PublicCampusOut]:
        where = ["1=1"]
        params: dict = {}
        if institution_id:
            where.append("institution_id = :iid")
            params["iid"] = institution_id
        if recognized_only:
            where.append("publication_campus_label = 'verified_hec_recognized_campus'")
        rows = self.db.execute(
            text(f"SELECT * FROM {self._vp}campuses WHERE {' AND '.join(where)} ORDER BY is_main_campus DESC, normalized_name ASC, campus_id ASC"),
            params,
        ).mappings().all()
        return [
            PublicCampusOut(
                campus_id=r["campus_id"],
                institution_id=r["institution_id"],
                official_name=r["official_name"],
                normalized_name=r["normalized_name"],
                campus_type=r["campus_type"],
                campus_record_origin=r["campus_record_origin"],
                province_territory=r["province_territory"],
                city=r["city"],
                hec_recognition_status=r["hec_recognition_status"],
                operational_status=r["operational_status"],
                is_main_campus=r["is_main_campus"],
                publication_campus_label=r["publication_campus_label"],
                caveats=_campus_caveats(r["publication_campus_label"]),
            )
            for r in rows
        ]

    def get_campus(self, campus_id: uuid.UUID) -> PublicCampusOut | None:
        r = self.db.execute(text(f"SELECT * FROM {self._vp}campuses WHERE campus_id = :cid"), {"cid": campus_id}).mappings().first()
        if not r:
            return None
        return PublicCampusOut(
            campus_id=r["campus_id"],
            institution_id=r["institution_id"],
            official_name=r["official_name"],
            normalized_name=r["normalized_name"],
            campus_type=r["campus_type"],
            campus_record_origin=r["campus_record_origin"],
            province_territory=r["province_territory"],
            city=r["city"],
            hec_recognition_status=r["hec_recognition_status"],
            operational_status=r["operational_status"],
            is_main_campus=r["is_main_campus"],
            publication_campus_label=r["publication_campus_label"],
            caveats=_campus_caveats(r["publication_campus_label"]),
        )

    def list_programs(
        self,
        *,
        q: str | None = None,
        institution_id: uuid.UUID | None = None,
        campus_id: uuid.UUID | None = None,
        level: str | None = None,
        mode: str | None = None,
        discipline_broad: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[PublicProgramSummary], int]:
        where = ["1=1"]
        params: dict = {}
        if q:
            where.append("p.official_title ILIKE :q")
            params["q"] = f"%{q}%"
        if institution_id:
            where.append("p.institution_id = :iid")
            params["iid"] = institution_id
        if campus_id:
            where.append(f"EXISTS (SELECT 1 FROM {self._vp}program_offerings o WHERE o.program_id = p.program_id AND o.campus_id = :cid)")
            params["cid"] = campus_id
        if level:
            where.append("p.level = :level")
            params["level"] = level
        if mode:
            where.append("p.mode = :mode")
            params["mode"] = mode
        if discipline_broad:
            where.append("p.discipline_broad = :disc")
            params["disc"] = discipline_broad

        w_sql = " AND ".join(where)
        total = self.db.execute(text(f"SELECT COUNT(*) FROM {self._vp}programs p WHERE {w_sql}"), params).scalar_one()
        params["limit"] = page_size
        params["offset"] = (page - 1) * page_size
        rows = self.db.execute(
            text(f"SELECT * FROM {self._vp}programs p WHERE {w_sql} ORDER BY p.official_title ASC, p.program_id ASC LIMIT :limit OFFSET :offset"),
            params,
        ).mappings().all()

        items = [
            PublicProgramSummary(
                program_id=r["program_id"],
                institution_id=r["institution_id"],
                official_title=r["official_title"],
                normalized_title=r["normalized_title"],
                award_title=r["award_title"],
                discipline_broad=r["discipline_broad"],
                discipline_specific=r["discipline_specific"],
                level=r["level"],
                mode=r["mode"],
                duration_years=float(r["duration_years"]) if r["duration_years"] is not None else None,
                credit_hours=float(r["credit_hours"]) if r["credit_hours"] is not None else None,
                provenance=_prov(r["official_program_url"], r["retrieved_at"]),
            )
            for r in rows
        ]
        return items, total

    def list_offerings(
        self,
        *,
        program_id: uuid.UUID | None = None,
        institution_id: uuid.UUID | None = None,
        campus_id: uuid.UUID | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[PublicOfferingOut], int]:
        where = ["1=1"]
        params: dict = {}
        if program_id:
            where.append("program_id = :pid")
            params["pid"] = program_id
        if institution_id:
            where.append("institution_id = :iid")
            params["iid"] = institution_id
        if campus_id:
            where.append("campus_id = :cid")
            params["cid"] = campus_id

        w_sql = " AND ".join(where)
        total = self.db.execute(text(f"SELECT COUNT(*) FROM {self._vp}program_offerings WHERE {w_sql}"), params).scalar_one()
        params["limit"] = page_size
        params["offset"] = (page - 1) * page_size
        rows = self.db.execute(
            text(f"SELECT * FROM {self._vp}program_offerings WHERE {w_sql} ORDER BY offering_id LIMIT :limit OFFSET :offset"),
            params,
        ).mappings().all()
        items = []
        for r in rows:
            cav = []
            if r["is_campus_unresolved"]:
                cav.append(CaveatItem(code="UNRESOLVED_CAMPUS", severity="warning", message=f"Campus '{r['raw_campus_name']}' is not linked to an HEC-recognized campus."))
            items.append(
                PublicOfferingOut(
                    offering_id=r["offering_id"],
                    program_id=r["program_id"],
                    campus_id=r["campus_id"],
                    institution_id=r["institution_id"],
                    raw_campus_name=r["raw_campus_name"],
                    campus_resolution_status=r["campus_resolution_status"],
                    is_campus_unresolved=r["is_campus_unresolved"],
                    mode=r["mode"],
                    study_shift=r["study_shift"],
                    provenance=_prov(r["official_url"], r["retrieved_at"]),
                    caveats=cav,
                )
            )
        return items, total

    def get_program_detail(self, program_id: uuid.UUID) -> PublicProgramDetail | None:
        r = self.db.execute(text(f"SELECT * FROM {self._vp}programs WHERE program_id = :pid"), {"pid": program_id}).mappings().first()
        if not r:
            return None
        offerings, _ = self.list_offerings(program_id=program_id, page=1, page_size=100)
        accs, _ = self.list_accreditations(institution_id=r["institution_id"], page=1, page_size=50)
        caveats: list[CaveatItem] = []
        for o in offerings:
            caveats.extend(o.caveats)
        return PublicProgramDetail(
            program_id=r["program_id"],
            institution_id=r["institution_id"],
            official_title=r["official_title"],
            normalized_title=r["normalized_title"],
            award_title=r["award_title"],
            discipline_broad=r["discipline_broad"],
            discipline_specific=r["discipline_specific"],
            level=r["level"],
            mode=r["mode"],
            duration_years=float(r["duration_years"]) if r["duration_years"] is not None else None,
            credit_hours=float(r["credit_hours"]) if r["credit_hours"] is not None else None,
            provenance=_prov(r["official_program_url"], r["retrieved_at"]),
            caveats=caveats,
            offerings=offerings,
            accreditations=accs,
        )

    def get_program_eligibility(self, program_id: uuid.UUID) -> tuple[list[PublicEligibilityRuleOut], bool]:
        prog = self.db.execute(text(f"SELECT institution_id FROM {self._vp}programs WHERE program_id = :pid"), {"pid": program_id}).first()
        if not prog:
            return [], False
        iid = prog[0]
        rows = self.db.execute(
            text(f"""
            SELECT * FROM {self._vp}eligibility_rules
            WHERE offering_id IN (SELECT offering_id FROM {self._vp}program_offerings WHERE program_id = :pid)
               OR (institution_id = :iid AND offering_id IS NULL)
            ORDER BY scope_type ASC, rule_id ASC
            """),
            {"pid": program_id, "iid": iid},
        ).mappings().all()
        rules = [
            PublicEligibilityRuleOut(
                rule_id=r["rule_id"],
                institution_id=r["institution_id"],
                offering_id=r["offering_id"],
                scope_type=r["scope_type"],
                academic_session=r["academic_session"],
                applicant_qualification=r["applicant_qualification"],
                minimum_marks_percent=float(r["minimum_marks_percent"]) if r["minimum_marks_percent"] is not None else None,
                minimum_grade=r["minimum_grade"],
                entry_test_name=r["entry_test_name"],
                entry_test_minimum=float(r["entry_test_minimum"]) if r["entry_test_minimum"] is not None else None,
                entry_test_weight_percent=float(r["entry_test_weight_percent"]) if r["entry_test_weight_percent"] is not None else None,
                official_wording=r["official_wording"],
                structured_criteria=r["structured_criteria"],
                provenance=_prov(r["source_url"], r["retrieved_at"]),
            )
            for r in rows
        ]
        return rules, True

    def list_admissions(
        self,
        *,
        scope: str = "current",
        institution_id: uuid.UUID | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[PublicAdmissionOut], int]:
        if scope == "current":
            sql = f"SELECT *, TRUE AS is_current FROM {self._vp}current_admissions"
        elif scope == "historical":
            sql = f"SELECT *, FALSE AS is_current FROM {self._vp}historical_admissions"
        else:
            sql = (
                f"SELECT *, TRUE AS is_current FROM {self._vp}current_admissions "
                "UNION ALL "
                f"SELECT *, FALSE AS is_current FROM {self._vp}historical_admissions"
            )

        where = ["1=1"]
        params: dict = {}
        if institution_id:
            where.append("institution_id = :iid")
            params["iid"] = institution_id
        w_sql = " AND ".join(where)

        total = self.db.execute(text(f"SELECT COUNT(*) FROM ({sql}) sub WHERE {w_sql}"), params).scalar_one()
        params["limit"] = page_size
        params["offset"] = (page - 1) * page_size
        rows = self.db.execute(
            text(f"SELECT * FROM ({sql}) sub WHERE {w_sql} ORDER BY application_deadline_date DESC NULLS LAST, cycle_id ASC LIMIT :limit OFFSET :offset"),
            params,
        ).mappings().all()

        items = []
        for r in rows:
            cav = []
            if r["effective_admission_state"] == "stale_open_claim":
                cav.append(CaveatItem(code="STALE_ADMISSION", severity="warning", message="Source lists status as open, but deadline has passed."))
            elif r["effective_admission_state"] == "unknown_undated":
                cav.append(CaveatItem(code="UNDATED_ADMISSION", severity="warning", message="Closing date not published; cannot confirm open admission."))
            items.append(
                PublicAdmissionOut(
                    cycle_id=r["cycle_id"],
                    institution_id=r["institution_id"],
                    offering_id=r["offering_id"],
                    academic_session=r["academic_session"],
                    cycle_name=r["cycle_name"],
                    application_open_date=r["application_open_date"],
                    application_deadline_date=r["application_deadline_date"],
                    test_date=r["test_date"],
                    source_admission_status=r["source_admission_status"],
                    effective_admission_state=r["effective_admission_state"],
                    is_current=r["is_current"],
                    provenance=_prov(r["source_url"], r["retrieved_at"]),
                    caveats=cav,
                )
            )
        return items, total

    def list_fees(
        self,
        *,
        scope: str = "current",
        institution_id: uuid.UUID | None = None,
        offering_id: uuid.UUID | None = None,
        currency: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[PublicFeeScheduleOut], int]:
        if scope == "current":
            sql = f"SELECT *, TRUE AS is_current, 'current'::TEXT AS fee_freshness_label FROM {self._vp}current_fee_schedules"
        elif scope == "historical":
            sql = f"SELECT *, FALSE AS is_current FROM {self._vp}historical_fee_schedules"
        else:
            sql = (
                f"SELECT schedule_id, institution_id, offering_id, academic_session, session_start_year, session_end_year, applicant_category, currency, billing_basis, source_url, verification_status, retrieved_at, TRUE AS is_current, 'current'::TEXT AS fee_freshness_label FROM {self._vp}current_fee_schedules "
                "UNION ALL "
                f"SELECT schedule_id, institution_id, offering_id, academic_session, session_start_year, session_end_year, applicant_category, currency, billing_basis, source_url, verification_status, retrieved_at, FALSE AS is_current, fee_freshness_label FROM {self._vp}historical_fee_schedules"
            )

        where = ["1=1"]
        params: dict = {}
        if institution_id:
            where.append("institution_id = :iid")
            params["iid"] = institution_id
        if offering_id:
            where.append("offering_id = :oid")
            params["oid"] = offering_id
        if currency:
            where.append("currency = :curr")
            params["curr"] = currency
        w_sql = " AND ".join(where)

        total = self.db.execute(text(f"SELECT COUNT(*) FROM ({sql}) sub WHERE {w_sql}"), params).scalar_one()
        params["limit"] = page_size
        params["offset"] = (page - 1) * page_size
        rows = self.db.execute(
            text(f"SELECT * FROM ({sql}) sub WHERE {w_sql} ORDER BY session_end_year DESC NULLS LAST, schedule_id ASC LIMIT :limit OFFSET :offset"),
            params,
        ).mappings().all()

        items = []
        for r in rows:
            comps = self.db.execute(
                text(f"SELECT * FROM {self._vp}fee_components WHERE schedule_id = :sid"),
                {"sid": r["schedule_id"]},
            ).mappings().all()
            cav = []
            if not r["is_current"]:
                cav.append(CaveatItem(code="HISTORICAL_OR_UNDATED_FEE", severity="warning", message=f"Fee schedule freshness: {r['fee_freshness_label']}."))
            items.append(
                PublicFeeScheduleOut(
                    schedule_id=r["schedule_id"],
                    institution_id=r["institution_id"],
                    offering_id=r["offering_id"],
                    academic_session=r["academic_session"],
                    session_start_year=r["session_start_year"],
                    session_end_year=r["session_end_year"],
                    applicant_category=r["applicant_category"],
                    currency=r["currency"],
                    billing_basis=r["billing_basis"],
                    is_current=r["is_current"],
                    fee_freshness_label=r["fee_freshness_label"],
                    components=[
                        PublicFeeComponentOut(
                            component_id=c["component_id"],
                            component_type=c["component_type"],
                            amount=float(c["amount"]),
                            currency=c["currency"],
                            is_refundable=c["is_refundable"],
                        )
                        for c in comps
                    ],
                    provenance=_prov(r["source_url"], r["retrieved_at"]),
                    caveats=cav,
                )
            )
        return items, total

    def list_scholarships(
        self,
        *,
        institution_id: uuid.UUID | None = None,
        scholarship_type: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[PublicScholarshipOut], int]:
        where = ["1=1"]
        params: dict = {}
        if institution_id:
            where.append("institution_id = :iid")
            params["iid"] = institution_id
        if scholarship_type:
            where.append("scholarship_type = :stype")
            params["stype"] = scholarship_type
        w_sql = " AND ".join(where)
        total = self.db.execute(text(f"SELECT COUNT(*) FROM {self._vp}scholarships WHERE {w_sql}"), params).scalar_one()
        params["limit"] = page_size
        params["offset"] = (page - 1) * page_size
        rows = self.db.execute(
            text(f"SELECT * FROM {self._vp}scholarships WHERE {w_sql} ORDER BY name ASC, scholarship_id ASC LIMIT :limit OFFSET :offset"),
            params,
        ).mappings().all()
        items = []
        for r in rows:
            cav = [CaveatItem(code="VERIFY_SCHOLARSHIP_DEADLINE", severity="info", message="Verify current intake deadline on university portal.")]
            if r["is_ongoing"] is None:
                cav.append(CaveatItem(code="SCHOLARSHIP_AVAILABILITY_UNKNOWN", severity="info", message="Scholarship ongoing availability is not verified in source data."))
            items.append(
                PublicScholarshipOut(
                    scholarship_id=r["scholarship_id"],
                    institution_id=r["institution_id"],
                    name=r["name"],
                    scholarship_type=r["scholarship_type"],
                    description=r["description"],
                    coverage_description=r["coverage_description"],
                    is_ongoing=r["is_ongoing"],
                    availability_status=r["availability_status"],
                    requires_portal_deadline_verification=r["requires_portal_deadline_verification"],
                    provenance=_prov(r["source_url"], r["retrieved_at"]),
                    caveats=cav,
                )
            )
        return items, total

    def list_accreditations(
        self,
        *,
        institution_id: uuid.UUID | None = None,
        authority_acronym: str | None = None,
        tier: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[PublicAccreditationOut], int]:
        where = ["1=1"]
        params: dict = {}
        if institution_id:
            where.append("institution_id = :iid")
            params["iid"] = institution_id
        if authority_acronym:
            where.append("authority_acronym = :auth")
            params["auth"] = authority_acronym
        if tier:
            where.append("publication_accreditation_tier = :tier")
            params["tier"] = tier
        w_sql = " AND ".join(where)
        total = self.db.execute(text(f"SELECT COUNT(*) FROM {self._vp}accreditations WHERE {w_sql}"), params).scalar_one()
        params["limit"] = page_size
        params["offset"] = (page - 1) * page_size
        rows = self.db.execute(
            text(f"SELECT * FROM {self._vp}accreditations WHERE {w_sql} ORDER BY authority_acronym, program_title, accreditation_id ASC LIMIT :limit OFFSET :offset"),
            params,
        ).mappings().all()
        items = [
            PublicAccreditationOut(
                accreditation_id=r["accreditation_id"],
                authority_acronym=r["authority_acronym"],
                institution_id=r["institution_id"],
                campus_id=r["campus_id"],
                program_title=r["program_title"],
                qualification_level=r["qualification_level"],
                status_normalized=r["status_normalized"],
                status_as_published=r["status_as_published"],
                publication_accreditation_tier=r["publication_accreditation_tier"],
                valid_from_date=r["valid_from_date"],
                valid_to_date=r["valid_to_date"],
                validity_precision=r["validity_precision"],
                batch_from=r["batch_from"],
                batch_to=r["batch_to"],
                session_start=r["session_start"],
                session_end=r["session_end"],
                provenance=_prov(r["source_url"], r["retrieved_at"]),
                caveats=_acc_caveats(r["publication_accreditation_tier"]),
            )
            for r in rows
        ]
        return items, total
