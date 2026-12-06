"""Administrative publication workflow and background-job inspection endpoints."""

import uuid
from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.api.v1.deps import require_roles
from app.db.session import get_db
from app.models.auth import User
from app.schemas.publication import (
    AdminInstitutionCreateRequest,
    BulkPublishRequest,
    BulkPublishResponse,
    RevisionCreateRequest,
    RevisionResponse,
    WorkflowActionRequest,
    WorkflowTransitionResponse,
)
from app.services.jobs import list_registered_jobs
from app.services.publication import PublicationService

router = APIRouter(prefix="/admin", tags=["admin-publication"])


@router.post("/workflow/{entity_type}/{entity_id}/submit", response_model=WorkflowTransitionResponse)
def submit_record(
    entity_type: str,
    entity_id: uuid.UUID,
    body: WorkflowActionRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> WorkflowTransitionResponse:
    return PublicationService(db, settings=getattr(request.app.state, "settings", None)).transition(
        entity_type=entity_type, entity_id=entity_id, target_state="submitted", actor=actor, reason=body.reason
    )


@router.post("/workflow/{entity_type}/{entity_id}/approve", response_model=WorkflowTransitionResponse)
def approve_record(
    entity_type: str,
    entity_id: uuid.UUID,
    body: WorkflowActionRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("reviewer", "admin")),
) -> WorkflowTransitionResponse:
    return PublicationService(db, settings=getattr(request.app.state, "settings", None)).transition(
        entity_type=entity_type, entity_id=entity_id, target_state="approved", actor=actor, reason=body.reason
    )


@router.post("/workflow/{entity_type}/{entity_id}/publish", response_model=WorkflowTransitionResponse)
def publish_record(
    entity_type: str,
    entity_id: uuid.UUID,
    body: WorkflowActionRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("reviewer", "admin")),
) -> WorkflowTransitionResponse:
    return PublicationService(db, settings=getattr(request.app.state, "settings", None)).transition(
        entity_type=entity_type, entity_id=entity_id, target_state="published", actor=actor, reason=body.reason
    )


@router.post("/workflow/bulk-publish", response_model=BulkPublishResponse)
def bulk_publish_records(
    body: BulkPublishRequest,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("admin")),
) -> BulkPublishResponse:
    return PublicationService(db, settings=getattr(request.app.state, "settings", None)).bulk_publish(body=body, actor=actor)


@router.post("/workflow/{entity_type}/{entity_id}/reject", response_model=WorkflowTransitionResponse)
def reject_record(
    entity_type: str,
    entity_id: uuid.UUID,
    body: WorkflowActionRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("reviewer", "admin")),
) -> WorkflowTransitionResponse:
    return PublicationService(db).transition(
        entity_type=entity_type, entity_id=entity_id, target_state="rejected", actor=actor, reason=body.reason
    )


@router.post("/workflow/{entity_type}/{entity_id}/archive", response_model=WorkflowTransitionResponse)
def archive_record(
    entity_type: str,
    entity_id: uuid.UUID,
    body: WorkflowActionRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("reviewer", "admin")),
) -> WorkflowTransitionResponse:
    return PublicationService(db).transition(
        entity_type=entity_type, entity_id=entity_id, target_state="archived", actor=actor, reason=body.reason
    )


@router.get("/jobs")
def get_jobs(actor: User = Depends(require_roles("admin"))) -> dict[str, list[dict[str, str]]]:
    return {"jobs": list_registered_jobs()}


@router.post("/institutions", response_model=WorkflowTransitionResponse, status_code=201)
def create_institution(
    body: AdminInstitutionCreateRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> WorkflowTransitionResponse:
    return PublicationService(db).create_institution(body=body, actor=actor)


@router.post("/revisions/{revision_id}/approve", response_model=RevisionResponse)
def approve_revision(
    revision_id: uuid.UUID,
    body: WorkflowActionRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("reviewer", "admin")),
) -> RevisionResponse:
    return PublicationService(db).transition_revision(revision_id=revision_id, target_state="approved", actor=actor, reason=body.reason)


@router.post("/revisions/{revision_id}/publish", response_model=RevisionResponse)
def publish_revision(
    revision_id: uuid.UUID,
    body: WorkflowActionRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("reviewer", "admin")),
) -> RevisionResponse:
    return PublicationService(db).transition_revision(revision_id=revision_id, target_state="published", actor=actor, reason=body.reason)


@router.post("/revisions/{revision_id}/reject", response_model=RevisionResponse)
def reject_revision(
    revision_id: uuid.UUID,
    body: WorkflowActionRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("reviewer", "admin")),
) -> RevisionResponse:
    return PublicationService(db).transition_revision(revision_id=revision_id, target_state="rejected", actor=actor, reason=body.reason)


@router.post("/revisions/{entity_type}/{entity_id}", response_model=RevisionResponse, status_code=201)
def create_revision(
    entity_type: str,
    entity_id: uuid.UUID,
    body: RevisionCreateRequest,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles("researcher", "reviewer", "admin")),
) -> RevisionResponse:
    return PublicationService(db).create_revision(entity_type=entity_type, entity_id=entity_id, body=body, actor=actor)
