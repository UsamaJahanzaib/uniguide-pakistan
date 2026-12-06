"""National Data Reconciliation and Human-Review Queue Service (Stage 20)."""

from datetime import datetime, timezone
from functools import lru_cache
import json
from pathlib import Path
from typing import Any
import uuid
from sqlalchemy import func, inspect, or_, select, text
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings, is_single_owner_actor
from app.core.exceptions import AppError
from app.models.academics import AdmissionCycle, EligibilityRule, FeeSchedule, Program, ProgramOffering, Scholarship
from app.models.auth import AuditEvent, User
from app.models.governance import ChangeLog, ReviewProposal
from app.models.institutions import Campus, Institution
from app.repositories.audit import AuditRepository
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

RECONCILED_ARTIFACT_PATH = (
    Path(__file__).resolve().parents[3] / "research" / "proposals" / "stage20" / "reconciled_national_proposals.json"
)


@lru_cache(maxsize=1)
def _load_reconciled_artifact() -> dict[str, Any]:
    if not RECONCILED_ARTIFACT_PATH.exists():
        return {
            "reconciliation_summary": {},
            "unresolved_65": [],
            "potential_duplicate_groups": [],
            "unresolved_offerings": [],
            "institutions": [],
        }
    with RECONCILED_ARTIFACT_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def _proposal_to_out(p: ReviewProposal) -> ReviewProposalOut:
    return ReviewProposalOut(
        proposal_id=p.proposal_id,
        queue_type=p.queue_type,
        entity_type=p.entity_type,
        entity_id=p.entity_id,
        institution_id=p.institution_id,
        institution_name=p.institution_name,
        title=p.title,
        previous_value=p.previous_value,
        proposed_value=p.proposed_value,
        source_url=p.source_url,
        academic_session=p.academic_session,
        evidence_status=p.evidence_status,
        governance_policy=getattr(p, "governance_policy", "TWO_PERSON"),
        proposal_state=p.proposal_state,
        submitted_by=p.submitted_by,
        reviewed_by=p.reviewed_by,
        approved_by=p.approved_by,
        submitted_at=p.submitted_at,
        reviewed_at=p.reviewed_at,
        approved_at=p.approved_at,
        review_notes=p.review_notes,
        rejection_reason=p.rejection_reason,
    )


class ReviewService:
    def __init__(self, db: Session, settings: Settings | None = None):
        self.db = db
        self.audit = AuditRepository(db)
        self.settings = settings or get_settings()

    def _has_proposals_table(self) -> bool:
        try:
            return bool(inspect(self.db.get_bind()).has_table("review_proposals"))
        except Exception:
            return False

    def get_summary(self) -> QueueSummaryResponse:
        art = _load_reconciled_artifact()
        rec_sum = art.get("reconciliation_summary", {})

        inst_total = self.db.scalar(select(func.count()).select_from(Institution)) or 0
        inst_draft = self.db.scalar(
            select(func.count()).select_from(Institution).where(Institution.publication_state == "draft")
        ) or 0
        inst_pub = self.db.scalar(
            select(func.count()).select_from(Institution).where(Institution.publication_state == "published")
        ) or 0
        inst_flagged = self.db.scalar(
            select(func.count()).select_from(Institution).where(
                or_(
                    Institution.institution_type == "classification_pending",
                    Institution.verification_status == "needs_review",
                    Institution.operational_status == "suspended",
                )
            )
        ) or 0
        camp_total = self.db.scalar(select(func.count()).select_from(Campus)) or 0
        camp_unv_main = self.db.scalar(
            select(func.count()).select_from(Campus).where(
                Campus.is_main_campus.is_(True), Campus.hec_recognition_status == "unverified"
            )
        ) or 0
        off_unres = self.db.scalar(
            select(func.count()).select_from(ProgramOffering).where(
                ProgramOffering.campus_resolution_status == "unresolved_campus"
            )
        ) or 0
        prog_total = self.db.scalar(select(func.count()).select_from(Program)) or 0
        elig_total = self.db.scalar(select(func.count()).select_from(EligibilityRule)) or 0
        elig_null = self.db.scalar(
            select(func.count()).select_from(EligibilityRule).where(
                text("structured_criteria IS NULL OR structured_criteria = 'null'::jsonb")
            )
        ) or 0
        adm_total = self.db.scalar(select(func.count()).select_from(AdmissionCycle)) or 0
        fee_total = self.db.scalar(select(func.count()).select_from(FeeSchedule)) or 0
        schol_total = self.db.scalar(select(func.count()).select_from(Scholarship)) or 0

        proposals_by_state: dict[str, int] = {}
        if self._has_proposals_table():
            rows = self.db.execute(
                select(ReviewProposal.proposal_state, func.count()).group_by(ReviewProposal.proposal_state)
            ).all()
            proposals_by_state = {st: int(cnt) for st, cnt in rows}

        return QueueSummaryResponse(
            institutions_total=int(inst_total),
            institutions_draft=int(inst_draft),
            institutions_published=int(inst_pub),
            institutions_flagged=int(inst_flagged),
            campuses_total=int(camp_total),
            campuses_unverified_main=int(camp_unv_main),
            offerings_unresolved_campus=int(off_unres),
            programs_db_total=int(prog_total),
            eligibility_rules_total=int(elig_total),
            eligibility_null_structured=int(elig_null),
            admissions_total=int(adm_total),
            fee_schedules_total=int(fee_total),
            scholarships_total=int(schol_total),
            unresolved_followup_total=len(art.get("unresolved_65", [])),
            reconciled_stage19_programs=int(rec_sum.get("valid_dedup_stage19_plus_recovery_programs", 0)),
            potential_duplicate_groups=int(rec_sum.get("potential_duplicate_groups_stage19", 0)),
            proposals_by_state=proposals_by_state,
        )

    def list_institutions(self, *, q: str | None = None, status: str | None = None, page: int = 1, page_size: int = 20) -> ReviewQueuePage:
        stmt = select(Institution)
        if q:
            stmt = stmt.where(Institution.canonical_name.ilike(f"%{q.strip()}%"))
        if status == "flagged":
            stmt = stmt.where(
                or_(
                    Institution.institution_type == "classification_pending",
                    Institution.verification_status == "needs_review",
                    Institution.operational_status == "suspended",
                )
            )
        elif status:
            stmt = stmt.where(Institution.publication_state == status)

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        rows = self.db.scalars(
            stmt.order_by(Institution.directory_index.asc().nulls_last(), Institution.canonical_name.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()

        items = [
            {
                "id": str(r.record_id),
                "directory_index": r.directory_index,
                "canonical_name": r.canonical_name,
                "sector": r.sector,
                "institution_type": r.institution_type,
                "province_territory": r.province_territory,
                "city": r.city,
                "operational_status": r.operational_status,
                "verification_status": r.verification_status,
                "publication_state": r.publication_state,
                "official_website_url": r.official_website_url,
                "detail_source_url": r.detail_source_url,
                "retrieved_at": r.retrieved_at.isoformat() if r.retrieved_at else None,
            }
            for r in rows
        ]
        return ReviewQueuePage(items=items, total=int(total), page=page, page_size=page_size)

    def list_campuses(self, *, q: str | None = None, status: str | None = None, page: int = 1, page_size: int = 20) -> ReviewQueuePage:
        stmt = select(Campus, Institution.canonical_name).join(
            Institution, Institution.record_id == Campus.parent_institution_id
        )
        if q:
            stmt = stmt.where(or_(Campus.official_name.ilike(f"%{q.strip()}%"), Institution.canonical_name.ilike(f"%{q.strip()}%")))
        if status == "unverified_main":
            stmt = stmt.where(Campus.is_main_campus.is_(True), Campus.hec_recognition_status == "unverified")
        elif status:
            stmt = stmt.where(Campus.hec_recognition_status == status)

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        rows = self.db.execute(
            stmt.order_by(Institution.canonical_name.asc(), Campus.is_main_campus.desc(), Campus.official_name.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()

        items = [
            {
                "id": str(c.record_id),
                "institution_id": str(c.parent_institution_id),
                "institution_name": inst_name,
                "campus_name": c.official_name,
                "campus_type": c.campus_type,
                "is_main_campus": c.is_main_campus,
                "city": c.city,
                "province_territory": c.province_territory,
                "address": c.address,
                "hec_recognition_status": c.hec_recognition_status,
                "operational_status": c.operational_status,
                "publication_state": c.publication_state,
            }
            for c, inst_name in rows
        ]
        return ReviewQueuePage(items=items, total=int(total), page=page, page_size=page_size)

    def list_programs(self, *, q: str | None = None, level: str | None = None, page: int = 1, page_size: int = 20) -> ReviewQueuePage:
        stmt = select(Program, Institution.canonical_name).join(
            Institution, Institution.record_id == Program.institution_id
        )
        if q:
            stmt = stmt.where(or_(Program.official_title.ilike(f"%{q.strip()}%"), Institution.canonical_name.ilike(f"%{q.strip()}%")))
        if level:
            stmt = stmt.where(Program.level == level)

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        rows = self.db.execute(
            stmt.order_by(Institution.canonical_name.asc(), Program.official_title.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        ).all()

        items = [
            {
                "id": str(p.program_id),
                "institution_id": str(p.institution_id),
                "institution_name": inst_name,
                "official_title": p.official_title,
                "level": p.level,
                "discipline_broad": p.discipline_broad,
                "duration_years": float(p.duration_years) if p.duration_years is not None else None,
                "verification_status": p.verification_status,
                "publication_state": p.publication_state,
            }
            for p, inst_name in rows
        ]
        return ReviewQueuePage(items=items, total=int(total), page=page, page_size=page_size)

    def list_eligibility(self, *, q: str | None = None, structured: str | None = None, page: int = 1, page_size: int = 20) -> ReviewQueuePage:
        stmt = select(EligibilityRule, Institution.canonical_name).join(
            Institution, Institution.record_id == EligibilityRule.institution_id
        )
        if q:
            stmt = stmt.where(or_(Institution.canonical_name.ilike(f"%{q.strip()}%"), EligibilityRule.official_wording.ilike(f"%{q.strip()}%")))
        if structured == "null":
            stmt = stmt.where(text("structured_criteria IS NULL OR structured_criteria = 'null'::jsonb"))
        elif structured == "populated":
            stmt = stmt.where(text("structured_criteria IS NOT NULL AND structured_criteria <> 'null'::jsonb"))

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        rows = self.db.execute(
            stmt.order_by(Institution.canonical_name.asc()).offset((page - 1) * page_size).limit(page_size)
        ).all()

        items = [
            {
                "id": str(r.rule_id),
                "institution_id": str(r.institution_id),
                "institution_name": inst_name,
                "offering_id": str(r.offering_id) if r.offering_id else None,
                "scope_type": r.scope_type,
                "academic_session": r.academic_session,
                "raw_rule_text": r.official_wording,
                "structured_criteria": r.structured_criteria,
                "source_url": r.source_url,
                "publication_state": r.publication_state,
            }
            for r, inst_name in rows
        ]
        return ReviewQueuePage(items=items, total=int(total), page=page, page_size=page_size)

    def list_admissions_fees(self, *, q: str | None = None, category: str = "admissions", page: int = 1, page_size: int = 20) -> ReviewQueuePage:
        if category == "fees":
            stmt = select(FeeSchedule, Institution.canonical_name).join(Institution, Institution.record_id == FeeSchedule.institution_id)
            if q:
                stmt = stmt.where(Institution.canonical_name.ilike(f"%{q.strip()}%"))
            total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
            rows = self.db.execute(stmt.order_by(Institution.canonical_name.asc()).offset((page - 1) * page_size).limit(page_size)).all()
            items = [
                {
                    "id": str(f.schedule_id),
                    "category": "fee_schedule",
                    "institution_name": inst_name,
                    "academic_session": f.academic_session,
                    "currency": f.currency,
                    "billing_basis": f.billing_basis,
                    "source_url": f.source_url,
                    "publication_state": f.publication_state,
                }
                for f, inst_name in rows
            ]
            return ReviewQueuePage(items=items, total=int(total), page=page, page_size=page_size)

        if category == "scholarships":
            stmt = select(Scholarship, Institution.canonical_name).join(Institution, Institution.record_id == Scholarship.institution_id)
            if q:
                stmt = stmt.where(or_(Institution.canonical_name.ilike(f"%{q.strip()}%"), Scholarship.name.ilike(f"%{q.strip()}%")))
            total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
            rows = self.db.execute(stmt.order_by(Institution.canonical_name.asc()).offset((page - 1) * page_size).limit(page_size)).all()
            items = [
                {
                    "id": str(s.scholarship_id),
                    "category": "scholarship",
                    "institution_name": inst_name,
                    "title": s.name,
                    "coverage_type": s.scholarship_type,
                    "source_url": s.source_url,
                    "publication_state": s.publication_state,
                }
                for s, inst_name in rows
            ]
            return ReviewQueuePage(items=items, total=int(total), page=page, page_size=page_size)

        stmt = select(AdmissionCycle, Institution.canonical_name).join(Institution, Institution.record_id == AdmissionCycle.institution_id)
        if q:
            stmt = stmt.where(Institution.canonical_name.ilike(f"%{q.strip()}%"))
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        rows = self.db.execute(stmt.order_by(Institution.canonical_name.asc()).offset((page - 1) * page_size).limit(page_size)).all()
        items = [
            {
                "id": str(a.cycle_id),
                "category": "admission_cycle",
                "institution_name": inst_name,
                "title": a.cycle_name,
                "academic_session": a.academic_session,
                "admission_status": a.admission_status,
                "application_deadline": a.application_deadline_date.isoformat() if a.application_deadline_date else None,
                "source_url": a.source_url,
                "publication_state": a.publication_state,
            }
            for a, inst_name in rows
        ]
        return ReviewQueuePage(items=items, total=int(total), page=page, page_size=page_size)

    def list_unresolved_followup(self, *, q: str | None = None, status: str | None = None, page: int = 1, page_size: int = 20) -> ReviewQueuePage:
        art = _load_reconciled_artifact()
        items = art.get("unresolved_65", [])
        if q:
            ql = q.strip().lower()
            items = [x for x in items if ql in x.get("canonical_name", "").lower()]
        if status:
            items = [x for x in items if x.get("status") == status]
        total = len(items)
        start = (page - 1) * page_size
        return ReviewQueuePage(items=items[start : start + page_size], total=total, page=page, page_size=page_size)

    def list_proposals(self, *, queue_type: str | None = None, state: str | None = None, q: str | None = None) -> list[ReviewProposalOut]:
        if not self._has_proposals_table():
            return []
        stmt = select(ReviewProposal)
        if queue_type:
            stmt = stmt.where(ReviewProposal.queue_type == queue_type)
        if state:
            stmt = stmt.where(ReviewProposal.proposal_state == state)
        if q:
            stmt = stmt.where(or_(ReviewProposal.institution_name.ilike(f"%{q.strip()}%"), ReviewProposal.title.ilike(f"%{q.strip()}%")))
        rows = self.db.scalars(stmt.order_by(ReviewProposal.submitted_at.desc())).all()
        return [_proposal_to_out(r) for r in rows]

    def create_proposal(self, *, body: ReviewProposalCreateRequest, actor: User) -> ReviewProposalOut:
        if not self._has_proposals_table():
            raise AppError("SCHEMA_NOT_MIGRATED", "review_proposals table is not present on this database.", status_code=503)
        p = ReviewProposal(
            queue_type=body.queue_type,
            entity_type=body.entity_type,
            entity_id=body.entity_id,
            institution_id=body.institution_id,
            institution_name=body.institution_name,
            title=body.title,
            previous_value=body.previous_value,
            proposed_value=body.proposed_value,
            source_url=body.source_url,
            academic_session=body.academic_session,
            evidence_status=body.evidence_status,
            proposal_state="submitted",
            submitted_by=actor.user_id,
        )
        self.db.add(p)
        self.db.flush()
        self.audit.log_change(
            entity_type="review_proposal",
            entity_id=p.proposal_id,
            field_name="proposal_state",
            old_value=None,
            new_value="submitted",
            changed_by=str(actor.user_id),
            reason=f"Submitted to {body.queue_type} queue",
        )
        self.audit.log_event(
            actor_id=actor.user_id,
            actor_role=actor.role,
            action="SUBMIT",
            entity_type="review_proposal",
            entity_id=p.proposal_id,
            metadata={"proposal_action": "PROPOSAL_SUBMIT", "queue_type": body.queue_type, "source_url": body.source_url},
        )
        self.db.commit()
        self.db.refresh(p)
        return _proposal_to_out(p)

    def review_proposal(self, *, proposal_id: uuid.UUID, body: ReviewDecisionRequest, actor: User) -> ReviewProposalOut:
        if not self._has_proposals_table():
            raise AppError("SCHEMA_NOT_MIGRATED", "review_proposals table is not present on this database.", status_code=503)
        p = self.db.scalar(select(ReviewProposal).where(ReviewProposal.proposal_id == proposal_id).with_for_update())
        if not p:
            raise AppError("NOT_FOUND", f"Proposal {proposal_id} not found", status_code=404)
        if p.proposal_state in ("approved", "rejected", "in_review"):
            raise AppError("INVALID_TRANSITION", f"Cannot review proposal already in '{p.proposal_state}' state", status_code=409)
        single_owner_ok = is_single_owner_actor(self.settings, actor)
        if p.submitted_by == actor.user_id and not single_owner_ok:
            raise AppError("TWO_PERSON_VIOLATION", "Researcher cannot review their own submitted proposal", status_code=403)

        old_state = p.proposal_state
        now = datetime.now(timezone.utc)
        p.reviewed_by = actor.user_id
        p.reviewed_at = now
        p.review_notes = body.reason

        if body.action == "accept":
            p.proposal_state = "in_review"
            if body.corrected_value is not None:
                p.proposed_value = body.corrected_value
            act_name = "SUBMIT"
            prop_action = "PROPOSAL_ACCEPT_FOR_APPROVAL"
        elif body.action == "request_correction":
            p.proposal_state = "correction_requested"
            if body.corrected_value is not None:
                p.proposed_value = body.corrected_value
            act_name = "REJECT"
            prop_action = "PROPOSAL_REQUEST_CORRECTION"
        else:
            p.proposal_state = "rejected"
            p.rejection_reason = body.reason
            act_name = "REJECT"
            prop_action = "PROPOSAL_REJECT"

        self.audit.log_change(
            entity_type="review_proposal",
            entity_id=p.proposal_id,
            field_name="proposal_state",
            old_value=old_state,
            new_value=p.proposal_state,
            changed_by=str(actor.user_id),
            reason=body.reason,
        )
        self.audit.log_event(
            actor_id=actor.user_id,
            actor_role=actor.role,
            action=act_name,
            entity_type="review_proposal",
            entity_id=p.proposal_id,
            metadata={"proposal_action": prop_action, "from": old_state, "to": p.proposal_state, "source_url": p.source_url, "reason": body.reason},
        )
        self.db.commit()
        self.db.refresh(p)
        return _proposal_to_out(p)

    def resubmit_proposal(self, *, proposal_id: uuid.UUID, body: ReviewResubmitRequest, actor: User) -> ReviewProposalOut:
        if not self._has_proposals_table():
            raise AppError("SCHEMA_NOT_MIGRATED", "review_proposals table is not present on this database.", status_code=503)
        p = self.db.scalar(select(ReviewProposal).where(ReviewProposal.proposal_id == proposal_id).with_for_update())
        if not p:
            raise AppError("NOT_FOUND", f"Proposal {proposal_id} not found", status_code=404)
        if p.proposal_state != "correction_requested":
            raise AppError(
                "INVALID_TRANSITION",
                f"Only proposals in 'correction_requested' can be resubmitted; current state is '{p.proposal_state}'",
                status_code=409,
            )
        old_state = p.proposal_state
        p.previous_value = p.proposed_value
        p.proposed_value = body.proposed_value
        p.source_url = body.source_url
        p.proposal_state = "submitted"
        p.submitted_by = actor.user_id
        p.submitted_at = datetime.now(timezone.utc)
        p.review_notes = body.reason
        self.audit.log_change(
            entity_type="review_proposal",
            entity_id=p.proposal_id,
            field_name="proposal_state",
            old_value=old_state,
            new_value="submitted",
            changed_by=str(actor.user_id),
            reason=body.reason,
        )
        self.audit.log_event(
            actor_id=actor.user_id,
            actor_role=actor.role,
            action="SUBMIT",
            entity_type="review_proposal",
            entity_id=p.proposal_id,
            metadata={"proposal_action": "PROPOSAL_RESUBMIT", "from": old_state, "to": "submitted", "source_url": body.source_url, "reason": body.reason},
        )
        self.db.commit()
        self.db.refresh(p)
        return _proposal_to_out(p)

    def approve_proposal(self, *, proposal_id: uuid.UUID, body: ReviewApproveRequest, actor: User) -> ReviewProposalOut:
        if not self._has_proposals_table():
            raise AppError("SCHEMA_NOT_MIGRATED", "review_proposals table is not present on this database.", status_code=503)
        p = self.db.scalar(select(ReviewProposal).where(ReviewProposal.proposal_id == proposal_id).with_for_update())
        if not p:
            raise AppError("NOT_FOUND", f"Proposal {proposal_id} not found", status_code=404)
        if p.proposal_state != "in_review":
            raise AppError(
                "INVALID_TRANSITION",
                f"Proposal must be accepted in review ('in_review') before final approval; current state is '{p.proposal_state}'",
                status_code=409,
            )
        single_owner_ok = is_single_owner_actor(self.settings, actor)
        if not single_owner_ok:
            if p.submitted_by == actor.user_id:
                raise AppError("TWO_PERSON_VIOLATION", "Submitter cannot perform final approval on their own proposal", status_code=403)
            if p.reviewed_by == actor.user_id:
                raise AppError("SEPARATE_APPROVER_REQUIRED", "Reviewer who accepted the proposal cannot perform final approval", status_code=403)
            applied_policy = "TWO_PERSON"
        else:
            applied_policy = "SINGLE_OWNER"

        old_state = p.proposal_state
        p.governance_policy = applied_policy
        p.proposal_state = "approved"
        p.approved_by = actor.user_id
        p.approved_at = datetime.now(timezone.utc)
        self.audit.log_change(
            entity_type="review_proposal",
            entity_id=p.proposal_id,
            field_name="proposal_state",
            old_value=old_state,
            new_value="approved",
            changed_by=str(actor.user_id),
            reason=f"[{applied_policy}] {body.reason}",
        )
        self.audit.log_event(
            actor_id=actor.user_id,
            actor_role=actor.role,
            action="APPROVE",
            entity_type="review_proposal",
            entity_id=p.proposal_id,
            metadata={
                "proposal_action": "PROPOSAL_APPROVE",
                "governance_policy": applied_policy,
                "owner_user_id": str(actor.user_id) if applied_policy == "SINGLE_OWNER" else None,
                "from": old_state,
                "to": "approved",
                "previous_value": p.previous_value,
                "approved_value": p.proposed_value,
                "source_url": p.source_url,
                "reason": body.reason,
            },
        )
        self.db.commit()
        self.db.refresh(p)
        return _proposal_to_out(p)

    def get_governance_status(self, *, actor: User) -> dict[str, Any]:
        active_approvers = self.db.scalar(
            select(func.count()).select_from(User).where(User.is_active.is_(True), User.role.in_(("admin", "reviewer")))
        ) or 0
        pending_count = 0
        my_submissions = 0
        my_corrections = 0
        if self._has_proposals_table():
            pending_count = self.db.scalar(
                select(func.count()).select_from(ReviewProposal).where(
                    ReviewProposal.proposal_state.in_(("submitted", "in_review", "correction_requested"))
                )
            ) or 0
            my_submissions = self.db.scalar(
                select(func.count()).select_from(ReviewProposal).where(ReviewProposal.submitted_by == actor.user_id)
            ) or 0
            my_corrections = self.db.scalar(
                select(func.count()).select_from(ReviewProposal).where(
                    ReviewProposal.submitted_by == actor.user_id,
                    ReviewProposal.proposal_state == "correction_requested",
                )
            ) or 0
        single_owner_ok = is_single_owner_actor(self.settings, actor)
        return {
            "email": actor.email,
            "role": actor.role,
            "is_active": actor.is_active,
            "mfa_enabled": actor.mfa_enabled,
            "governance_policy": self.settings.governance_policy,
            "permissions": {
                "can_submit": actor.role in ("researcher", "reviewer", "admin"),
                "can_review": actor.role in ("reviewer", "admin"),
                "can_manage_queues": actor.role == "admin",
                "can_self_approve": single_owner_ok,
            },
            "active_approver_accounts": int(active_approvers),
            "separate_approver_required": not single_owner_ok,
            "pending_review_count": int(pending_count),
            "my_submissions_count": int(my_submissions),
            "my_correction_requests_count": int(my_corrections),
        }

    def list_audit_history(self, *, entity_id: uuid.UUID | None = None, limit: int = 50) -> AuditHistoryOut:
        stmt = select(AuditEvent).order_by(AuditEvent.created_at.desc()).limit(limit)
        if entity_id:
            stmt = select(AuditEvent).where(AuditEvent.entity_id == entity_id).order_by(AuditEvent.created_at.desc()).limit(limit)
        rows = self.db.scalars(stmt).all()
        items = [
            {
                "event_id": str(e.event_id),
                "actor_id": str(e.actor_id) if e.actor_id else None,
                "actor_role": e.actor_role,
                "action": e.action,
                "entity_type": e.entity_type,
                "entity_id": str(e.entity_id) if e.entity_id else None,
                "metadata": e.event_metadata,
                "created_at": e.created_at.isoformat(),
            }
            for e in rows
        ]
        return AuditHistoryOut(items=items, total=len(items))
