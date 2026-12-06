"""Administrative National Data Reconciliation & Human-Review Queue Endpoints (Stage 20)."""

import uuid
from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.api.v1.deps import require_roles
from app.db.session import get_db
from app.models.auth import User
from app.schemas.review import (
    AuditHistoryOut,
    QueueSummaryResponse,
    ReviewApproveRequest,
    ReviewDecisionRequest,
    ReviewProposalCreateRequest,
    ReviewProposalOut,
    ReviewQueuePage,
    ReviewResubmitRequest,
)
from app.services.review_service import ReviewService

router = APIRouter(prefix="/admin/review", tags=["admin-review"])


@router.get("/summary", response_model=QueueSummaryResponse)
def get_queue_summary(
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> QueueSummaryResponse:
    return ReviewService(db).get_summary()


@router.get("/institutions", response_model=ReviewQueuePage)
def list_institutions_queue(
    q: str | None = Query(default=None),
    status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> ReviewQueuePage:
    return ReviewService(db).list_institutions(q=q, status=status, page=page, page_size=page_size)


@router.get("/campuses", response_model=ReviewQueuePage)
def list_campuses_queue(
    q: str | None = Query(default=None),
    status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> ReviewQueuePage:
    return ReviewService(db).list_campuses(q=q, status=status, page=page, page_size=page_size)


@router.get("/programs", response_model=ReviewQueuePage)
def list_programs_queue(
    q: str | None = Query(default=None),
    level: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> ReviewQueuePage:
    return ReviewService(db).list_programs(q=q, level=level, page=page, page_size=page_size)


@router.get("/eligibility", response_model=ReviewQueuePage)
def list_eligibility_queue(
    q: str | None = Query(default=None),
    structured: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> ReviewQueuePage:
    return ReviewService(db).list_eligibility(q=q, structured=structured, page=page, page_size=page_size)


@router.get("/admissions-fees", response_model=ReviewQueuePage)
def list_admissions_fees_queue(
    q: str | None = Query(default=None),
    category: str = Query(default="admissions"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> ReviewQueuePage:
    return ReviewService(db).list_admissions_fees(q=q, category=category, page=page, page_size=page_size)


@router.get("/unresolved", response_model=ReviewQueuePage)
def list_unresolved_queue(
    q: str | None = Query(default=None),
    status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> ReviewQueuePage:
    return ReviewService(db).list_unresolved_followup(q=q, status=status, page=page, page_size=page_size)


@router.get("/proposals", response_model=list[ReviewProposalOut])
def list_proposals(
    queue_type: str | None = Query(default=None),
    state: str | None = Query(default=None),
    q: str | None = Query(default=None),
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> list[ReviewProposalOut]:
    return ReviewService(db).list_proposals(queue_type=queue_type, state=state, q=q)


@router.post("/proposals", response_model=ReviewProposalOut, status_code=201)
def submit_proposal(
    body: ReviewProposalCreateRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> ReviewProposalOut:
    return ReviewService(db).create_proposal(body=body, actor=actor)


@router.post("/proposals/{proposal_id}/review", response_model=ReviewProposalOut)
def review_proposal(
    proposal_id: uuid.UUID,
    body: ReviewDecisionRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("reviewer", "admin")),
) -> ReviewProposalOut:
    return ReviewService(db, settings=getattr(request.app.state, "settings", None)).review_proposal(
        proposal_id=proposal_id, body=body, actor=actor
    )


@router.post("/proposals/{proposal_id}/resubmit", response_model=ReviewProposalOut)
def resubmit_proposal(
    proposal_id: uuid.UUID,
    body: ReviewResubmitRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> ReviewProposalOut:
    return ReviewService(db, settings=getattr(request.app.state, "settings", None)).resubmit_proposal(
        proposal_id=proposal_id, body=body, actor=actor
    )


@router.post("/proposals/{proposal_id}/approve", response_model=ReviewProposalOut)
def approve_proposal(
    proposal_id: uuid.UUID,
    body: ReviewApproveRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("reviewer", "admin")),
) -> ReviewProposalOut:
    return ReviewService(db, settings=getattr(request.app.state, "settings", None)).approve_proposal(
        proposal_id=proposal_id, body=body, actor=actor
    )


@router.get("/governance-status")
def get_governance_status(
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> dict:
    return ReviewService(db, settings=getattr(request.app.state, "settings", None)).get_governance_status(actor=actor)


@router.get("/audit-history", response_model=AuditHistoryOut)
def get_audit_history(
    entity_id: uuid.UUID | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> AuditHistoryOut:
    return ReviewService(db).list_audit_history(entity_id=entity_id, limit=limit)
