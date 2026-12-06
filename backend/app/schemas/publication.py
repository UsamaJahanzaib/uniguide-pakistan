"""Publication workflow request/response schemas."""

from datetime import datetime
from typing import Literal
import uuid
from pydantic import BaseModel, Field


PublicationState = Literal["draft", "submitted", "approved", "published", "rejected", "archived"]


class WorkflowActionRequest(BaseModel):
    reason: str = Field(..., min_length=3)
    source_url: str | None = None


class WorkflowTransitionResponse(BaseModel):
    entity_type: str
    entity_id: uuid.UUID
    publication_state: PublicationState
    submitted_by: uuid.UUID | None = None
    approved_by: uuid.UUID | None = None
    approved_at: datetime | None = None
    published_at: datetime | None = None


class AdminInstitutionCreateRequest(BaseModel):
    canonical_name: str = Field(..., min_length=2)
    official_name_as_published: str = Field(..., min_length=2)
    short_name: str | None = None
    slug: str = Field(..., min_length=2)
    sector: Literal["public", "private"]
    institution_type: str = "university"
    province_territory: str
    city: str | None = None
    operational_status: Literal["active", "suspended"] = "active"
    verification_status: Literal["official_listed", "needs_review", "expired"] = "official_listed"
    official_website_url: str | None = None
    detail_source_url: str = Field(..., min_length=5)
    submit_immediately: bool = True
    reason: str = Field(..., min_length=3)


class RevisionCreateRequest(BaseModel):
    proposed_changes: dict[str, str | None] = Field(..., min_length=1)
    source_url: str = Field(..., min_length=5)
    reason: str = Field(..., min_length=3)


class BulkPublishItem(BaseModel):
    entity_type: str
    entity_id: uuid.UUID


class BulkPublishRequest(BaseModel):
    items: list[BulkPublishItem] = Field(..., min_length=1, max_length=100)
    reason: str = Field(..., min_length=5, max_length=500)
    confirmation_phrase: Literal["CONFIRM_BULK_PUBLISH"]
    current_password: str | None = None
    totp_code: str | None = None


class BulkPublishResponse(BaseModel):
    published_count: int
    governance_policy: str
    results: list[WorkflowTransitionResponse]


class RevisionResponse(BaseModel):
    revision_id: uuid.UUID
    entity_type: str
    entity_id: uuid.UUID
    proposed_changes: dict
    revision_state: Literal["submitted", "approved", "published", "rejected"]
    submitted_by: uuid.UUID
    approved_by: uuid.UUID | None = None
    submitted_at: datetime
    approved_at: datetime | None = None
    published_at: datetime | None = None
