"""Public student-facing read-only endpoints backed strictly by uniguide_public_ro and published_* views."""

from collections.abc import Callable
import math
from typing import Literal
import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.v1.career_guidance import build_career_guidance_router
from app.core.exceptions import AppError
from app.db.session import get_public_db
from app.repositories.public import PublicRepository
from app.schemas.common import CaveatItem
from app.schemas.public import (
    CompareRequest,
    CompareResponse,
    ComparedInstitutionItem,
    ComparedProgramItem,
    PaginatedResponse,
    PublicAccreditationOut,
    PublicAdmissionOut,
    PublicCampusOut,
    PublicEligibilityResponse,
    PublicFeeScheduleOut,
    PublicOfferingOut,
    PublicProgramDetail,
    PublicProgramSummary,
    PublicScholarshipOut,
    PublicUniversityDetail,
    PublicUniversitySummary,
)


def _paginate(items: list, total: int, page: int, page_size: int) -> PaginatedResponse:
    total_pages = max(1, math.ceil(total / page_size)) if total > 0 else 0
    return PaginatedResponse(items=items, total=total, page=page, page_size=page_size, total_pages=total_pages)


def build_public_router(
    *,
    prefix: str = "/public",
    get_db_dep: Callable = get_public_db,
    view_prefix: str = "published_",
    tags: list[str] | None = None,
) -> APIRouter:
    """Build a read-only student discovery router for either published_* or preview_* views."""
    r = APIRouter(prefix=prefix, tags=tags or ["public-read"])
    not_found_label = "Preview" if view_prefix == "preview_" else "Published"

    @r.get("/universities", response_model=PaginatedResponse[PublicUniversitySummary])
    def search_universities(
        q: str | None = None,
        sector: Literal["public", "private"] | None = None,
        province: str | None = None,
        city: str | None = None,
        institution_type: str | None = None,
        sort: Literal["canonical_name", "city"] = "canonical_name",
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        db: Session = Depends(get_db_dep),
    ):
        items, total = PublicRepository(db, view_prefix=view_prefix).list_universities(
            q=q, sector=sector, province=province, city=city, institution_type=institution_type, sort=sort, page=page, page_size=page_size
        )
        return _paginate(items, total, page, page_size)

    @r.get("/universities/{slug}", response_model=PublicUniversityDetail)
    def get_university_detail(slug: str, db: Session = Depends(get_db_dep)):
        detail = PublicRepository(db, view_prefix=view_prefix).get_university_by_slug(slug)
        if not detail:
            raise AppError("NOT_FOUND", f"{not_found_label} university '{slug}' not found", status_code=404)
        return detail

    @r.get("/universities/{slug}/campuses", response_model=list[PublicCampusOut])
    def get_university_campuses(slug: str, recognized_only: bool = False, db: Session = Depends(get_db_dep)):
        repo = PublicRepository(db, view_prefix=view_prefix)
        uni = repo.get_university_by_slug(slug)
        if not uni:
            raise AppError("NOT_FOUND", f"{not_found_label} university '{slug}' not found", status_code=404)
        return repo.list_campuses(institution_id=uni.institution_id, recognized_only=recognized_only)

    @r.get("/campuses/{campus_id}", response_model=PublicCampusOut)
    def get_campus_detail(campus_id: uuid.UUID, db: Session = Depends(get_db_dep)):
        campus = PublicRepository(db, view_prefix=view_prefix).get_campus(campus_id)
        if not campus:
            raise AppError("NOT_FOUND", f"{not_found_label} campus '{campus_id}' not found", status_code=404)
        return campus

    @r.get("/programs", response_model=PaginatedResponse[PublicProgramSummary])
    def search_programs(
        q: str | None = None,
        institution_id: uuid.UUID | None = None,
        campus_id: uuid.UUID | None = None,
        level: str | None = None,
        mode: str | None = None,
        discipline_broad: str | None = None,
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        db: Session = Depends(get_db_dep),
    ):
        items, total = PublicRepository(db, view_prefix=view_prefix).list_programs(
            q=q, institution_id=institution_id, campus_id=campus_id, level=level, mode=mode, discipline_broad=discipline_broad, page=page, page_size=page_size
        )
        return _paginate(items, total, page, page_size)

    @r.get("/programs/{program_id}", response_model=PublicProgramDetail)
    def get_program_detail(program_id: uuid.UUID, db: Session = Depends(get_db_dep)):
        prog = PublicRepository(db, view_prefix=view_prefix).get_program_detail(program_id)
        if not prog:
            raise AppError("NOT_FOUND", f"{not_found_label} program '{program_id}' not found", status_code=404)
        return prog

    @r.get("/offerings", response_model=PaginatedResponse[PublicOfferingOut])
    def list_offerings(
        program_id: uuid.UUID | None = None,
        institution_id: uuid.UUID | None = None,
        campus_id: uuid.UUID | None = None,
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        db: Session = Depends(get_db_dep),
    ):
        items, total = PublicRepository(db, view_prefix=view_prefix).list_offerings(
            program_id=program_id, institution_id=institution_id, campus_id=campus_id, page=page, page_size=page_size
        )
        return _paginate(items, total, page, page_size)

    @r.get("/programs/{program_id}/eligibility", response_model=PublicEligibilityResponse)
    def get_program_eligibility(program_id: uuid.UUID, db: Session = Depends(get_db_dep)):
        rules, exists = PublicRepository(db, view_prefix=view_prefix).get_program_eligibility(program_id)
        if not exists:
            raise AppError("NOT_FOUND", f"{not_found_label} program '{program_id}' not found", status_code=404)
        if not rules:
            return PublicEligibilityResponse(
                program_id=program_id,
                eligibility_status="unverified",
                rules=[],
                caveats=[CaveatItem(code="ELIGIBILITY_UNVERIFIED", severity="warning", message="Official eligibility rules could not be verified for this program.")],
            )
        return PublicEligibilityResponse(program_id=program_id, eligibility_status="verified", rules=rules)

    @r.get("/admissions", response_model=PaginatedResponse[PublicAdmissionOut])
    def list_admissions(
        scope: Literal["current", "historical", "all"] = "current",
        institution_id: uuid.UUID | None = None,
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        db: Session = Depends(get_db_dep),
    ):
        items, total = PublicRepository(db, view_prefix=view_prefix).list_admissions(scope=scope, institution_id=institution_id, page=page, page_size=page_size)
        return _paginate(items, total, page, page_size)

    @r.get("/fees", response_model=PaginatedResponse[PublicFeeScheduleOut])
    def list_fees(
        scope: Literal["current", "historical", "all"] = "current",
        institution_id: uuid.UUID | None = None,
        offering_id: uuid.UUID | None = None,
        currency: Literal["PKR", "USD"] | None = None,
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        db: Session = Depends(get_db_dep),
    ):
        items, total = PublicRepository(db, view_prefix=view_prefix).list_fees(
            scope=scope, institution_id=institution_id, offering_id=offering_id, currency=currency, page=page, page_size=page_size
        )
        return _paginate(items, total, page, page_size)

    @r.get("/scholarships", response_model=PaginatedResponse[PublicScholarshipOut])
    def list_scholarships(
        institution_id: uuid.UUID | None = None,
        scholarship_type: str | None = None,
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        db: Session = Depends(get_db_dep),
    ):
        items, total = PublicRepository(db, view_prefix=view_prefix).list_scholarships(
            institution_id=institution_id, scholarship_type=scholarship_type, page=page, page_size=page_size
        )
        return _paginate(items, total, page, page_size)

    @r.get("/accreditations", response_model=PaginatedResponse[PublicAccreditationOut])
    def list_accreditations(
        institution_id: uuid.UUID | None = None,
        authority_acronym: str | None = None,
        tier: str | None = None,
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        db: Session = Depends(get_db_dep),
    ):
        items, total = PublicRepository(db, view_prefix=view_prefix).list_accreditations(
            institution_id=institution_id, authority_acronym=authority_acronym, tier=tier, page=page, page_size=page_size
        )
        return _paginate(items, total, page, page_size)

    @r.post("/compare", response_model=CompareResponse)
    def compare_entities(body: CompareRequest, db: Session = Depends(get_db_dep)):
        repo = PublicRepository(db, view_prefix=view_prefix)
        comp_insts = []
        for iid in body.institution_ids:
            inst = repo.get_university_by_id(iid)
            if not inst:
                raise AppError("NOT_FOUND", f"{not_found_label} institution '{iid}' not found", status_code=404)
            _, open_cnt = repo.list_admissions(scope="current", institution_id=iid, page=1, page_size=1)
            _, fee_cnt = repo.list_fees(scope="current", institution_id=iid, page=1, page_size=1)
            cav = list(inst.caveats)
            if open_cnt == 0:
                cav.append(CaveatItem(code="NO_CURRENT_OPEN_ADMISSIONS", severity="info", message="No verified currently open admission cycles."))
            comp_insts.append(
                ComparedInstitutionItem(
                    institution=inst,
                    current_open_admissions_count=open_cnt,
                    current_fee_schedules_count=fee_cnt,
                    caveats=cav,
                )
            )

        comp_progs = []
        for pid in body.program_ids:
            prog = repo.get_program_detail(pid)
            if not prog:
                raise AppError("NOT_FOUND", f"{not_found_label} program '{pid}' not found", status_code=404)
            cav = list(prog.caveats)
            for acc in prog.accreditations:
                cav.extend(acc.caveats)
            comp_progs.append(ComparedProgramItem(program=prog, caveats=cav))

        return CompareResponse(institutions=comp_insts, programs=comp_progs)

    r.include_router(build_career_guidance_router(get_db_dep=get_db_dep, view_prefix=view_prefix))
    return r


router = build_public_router()
