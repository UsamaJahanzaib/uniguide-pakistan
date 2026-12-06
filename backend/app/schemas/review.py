"""Pydantic schemas for Stage 20 National Data Reconciliation & Human Review queues."""

from datetime import datetime
from typing import Any, Literal
import uuid
from pydantic import BaseModel, Field, field_validator

QueueType = Literal[
    "institution_identity",
    "campus",
    "program",
    "eligibility",
    "admissions_fees_scholarships",
    "unresolved_followup",
]

ProposalState = Literal[
    "submitted",
    "in_review",
    "correction_requested",
    "approved",
    "rejected",
]


class QueueSummaryResponse(BaseModel):
    institutions_total: int
    institutions_draft: int
    institutions_published: int
    institutions_flagged: int
    campuses_total: int
    campuses_unverified_main: int
    offerings_unresolved_campus: int
    programs_db_total: int
    eligibility_rules_total: int
    eligibility_null_structured: int
    admissions_total: int
    fee_schedules_total: int
    scholarships_total: int
    unresolved_followup_total: int
    reconciled_stage19_programs: int
    potential_duplicate_groups: int
    proposals_by_state: dict[str, int] = Field(default_factory=dict)


class ReviewQueuePage(BaseModel):
    items: list[dict[str, Any]]
    total: int
    page: int
    page_size: int


class ReviewProposalCreateRequest(BaseModel):
    queue_type: QueueType
    entity_type: str = Field(..., min_length=2, max_length=60)
    entity_id: uuid.UUID | None = None
    institution_id: uuid.UUID | None = None
    institution_name: str = Field(..., min_length=2, max_length=240)
    title: str = Field(..., min_length=2, max_length=240)
    previous_value: dict[str, Any] | None = None
    proposed_value: dict[str, Any]
    source_url: str = Field(..., min_length=8, max_length=500)
    academic_session: str | None = Field(default=None, max_length=80)
    evidence_status: str = Field(default="NEEDS_MANUAL_VERIFICATION", max_length=60)

    @field_validator("source_url")
    @classmethod
    def validate_source_url(cls, v: str) -> str:
        s = v.strip()
        if not (s.startswith("https://") or s.startswith("http://")) or len(s) < 12:
            raise ValueError("source_url must be a valid http:// or https:// evidence URL")
        return s


class ReviewResubmitRequest(BaseModel):
    proposed_value: dict[str, Any]
    source_url: str = Field(..., min_length=8, max_length=500)
    reason: str = Field(..., min_length=3, max_length=500)

    @field_validator("source_url")
    @classmethod
    def validate_source_url(cls, v: str) -> str:
        s = v.strip()
        if not (s.startswith("https://") or s.startswith("http://")) or len(s) < 12:
            raise ValueError("source_url must be a valid http:// or https:// evidence URL")
        return s


class ReviewDecisionRequest(BaseModel):
    action: Literal["accept", "reject", "request_correction"]
    reason: str = Field(..., min_length=3, max_length=500)
    corrected_value: dict[str, Any] | None = None


class ReviewApproveRequest(BaseModel):
    reason: str = Field(..., min_length=3, max_length=500)


class ReviewProposalOut(BaseModel):
    proposal_id: uuid.UUID
    queue_type: str
    entity_type: str
    entity_id: uuid.UUID | None = None
    institution_id: uuid.UUID | None = None
    institution_name: str
    title: str
    previous_value: dict[str, Any] | None = None
    proposed_value: dict[str, Any]
    source_url: str
    academic_session: str | None = None
    evidence_status: str
    governance_policy: str = "TWO_PERSON"
    proposal_state: str
    submitted_by: uuid.UUID
    reviewed_by: uuid.UUID | None = None
    approved_by: uuid.UUID | None = None
    submitted_at: datetime
    reviewed_at: datetime | None = None
    approved_at: datetime | None = None
    review_notes: str | None = None
    rejection_reason: str | None = None


class AuditHistoryOut(BaseModel):
    items: list[dict[str, Any]]
    total: int
