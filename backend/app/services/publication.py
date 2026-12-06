"""Transactional publication workflow service enforcing two-person approval and audit logging."""

from datetime import datetime, timezone
import uuid
from sqlalchemy import inspect, select, text
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings, is_single_owner_actor
from app.core.exceptions import AppError
from app.core.security import verify_password, verify_totp_code
from app.models.auth import User
from app.models.governance import EntityRevision
from app.models.institutions import Institution
from app.repositories.audit import AuditRepository
from app.repositories.publication import PublicationRepository
from app.schemas.publication import (
    AdminInstitutionCreateRequest,
    BulkPublishRequest,
    BulkPublishResponse,
    RevisionCreateRequest,
    RevisionResponse,
    WorkflowTransitionResponse,
)

ALLOWED_TRANSITIONS = {
    "draft": {"submitted", "archived"},
    "submitted": {"approved", "rejected", "archived"},
    "approved": {"published", "archived"},
    "published": {"archived"},
    "rejected": {"draft", "archived"},
    "archived": set(),
}


class PublicationService:
    def __init__(self, db: Session, settings: Settings | None = None):
        self.db = db
        self.repo = PublicationRepository(db)
        self.audit = AuditRepository(db)
        self.settings = settings or get_settings()

    def transition(
        self,
        *,
        entity_type: str,
        entity_id: uuid.UUID,
        target_state: str,
        actor: User,
        reason: str,
    ) -> WorkflowTransitionResponse:
        entity = self.repo.get_entity(entity_type, entity_id)
        if not entity:
            raise AppError("NOT_FOUND", f"{entity_type} {entity_id} not found", status_code=404)

        current_state = entity.publication_state
        if target_state not in ALLOWED_TRANSITIONS.get(current_state, set()):
            raise AppError(
                "INVALID_TRANSITION",
                f"Cannot transition from '{current_state}' to '{target_state}'",
                status_code=409,
            )

        now = datetime.now(timezone.utc)

        if target_state == "submitted":
            if actor.role not in ("researcher", "reviewer", "admin"):
                raise AppError("FORBIDDEN", "Insufficient role to submit", status_code=403)
            entity.submitted_by = actor.user_id
            entity.submitted_at = now
            action = "SUBMIT"

        elif target_state in ("approved", "published", "rejected"):
            if actor.role not in ("reviewer", "admin"):
                raise AppError("FORBIDDEN", "Only reviewer or admin can approve, publish, or reject", status_code=403)
            single_owner_ok = is_single_owner_actor(self.settings, actor)
            if target_state in ("approved", "published") and entity.submitted_by == actor.user_id and not single_owner_ok:
                raise AppError(
                    "TWO_PERSON_VIOLATION",
                    "Submitter cannot approve or publish their own submission",
                    status_code=403,
                )
            applied_policy = "SINGLE_OWNER" if single_owner_ok else "TWO_PERSON"
            if target_state in ("approved", "published") and applied_policy == "SINGLE_OWNER":
                tbl_name = entity.__tablename__
                cols = {c["name"] for c in inspect(self.db.get_bind()).get_columns(tbl_name)}
                if "governance_policy" in cols:
                    pk_col = list(entity.__table__.primary_key.columns)[0].name
                    self.db.execute(
                        text(f"UPDATE {tbl_name} SET governance_policy = 'SINGLE_OWNER' WHERE {pk_col} = :eid"),
                        {"eid": entity_id},
                    )
            if target_state == "approved":
                entity.approved_by = actor.user_id
                entity.approved_at = now
                action = "APPROVE"
            elif target_state == "published":
                if not entity.approved_by or not entity.approved_at:
                    raise AppError("MISSING_APPROVAL_METADATA", "Record must be approved before publishing", status_code=409)
                entity.published_at = now
                action = "PUBLISH"
            else:
                action = "REJECT"

        elif target_state == "archived":
            if actor.role not in ("reviewer", "admin"):
                raise AppError("FORBIDDEN", "Only reviewer or admin can archive", status_code=403)
            action = "ARCHIVE"
        else:
            action = "SUBMIT"

        entity.publication_state = target_state
        self.audit.log_change(
            entity_type=entity_type,
            entity_id=entity_id,
            field_name="publication_state",
            old_value=current_state,
            new_value=target_state,
            changed_by=str(actor.user_id),
            reason=reason,
        )
        self.audit.log_event(
            actor_id=actor.user_id,
            actor_role=actor.role,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            metadata={"from": current_state, "to": target_state, "reason": reason, "governance_policy": self.settings.governance_policy},
        )
        self.db.commit()

        return WorkflowTransitionResponse(
            entity_type=entity_type,
            entity_id=entity_id,
            publication_state=entity.publication_state,
            submitted_by=entity.submitted_by,
            approved_by=entity.approved_by,
            approved_at=entity.approved_at,
            published_at=entity.published_at,
        )

    def create_institution(self, *, body: AdminInstitutionCreateRequest, actor: User) -> WorkflowTransitionResponse:
        if actor.role not in ("researcher", "reviewer", "admin"):
            raise AppError("FORBIDDEN", "Insufficient role", status_code=403)
        now = datetime.now(timezone.utc)
        rec_id = uuid.uuid4()
        state = "submitted" if body.submit_immediately else "draft"
        inst = Institution(
            record_id=rec_id,
            canonical_name=body.canonical_name,
            official_name_as_published=body.official_name_as_published,
            short_name=body.short_name,
            slug=body.slug,
            sector=body.sector,
            institution_type=body.institution_type,
            province_territory=body.province_territory,
            city=body.city,
            operational_status=body.operational_status,
            verification_status=body.verification_status,
            official_website_url=body.official_website_url,
            detail_source_url=body.detail_source_url,
            retrieved_at=now,
            publication_state=state,
            submitted_by=actor.user_id,
            submitted_at=now,
        )
        self.db.add(inst)
        self.db.flush()
        self.audit.log_change(
            entity_type="institution", entity_id=rec_id, field_name="publication_state",
            old_value=None, new_value=state, changed_by=str(actor.user_id), reason=body.reason,
        )
        self.audit.log_event(
            actor_id=actor.user_id, actor_role=actor.role, action="SUBMIT",
            entity_type="institution", entity_id=rec_id, metadata={"reason": body.reason, "initial_state": state},
        )
        self.db.commit()
        return WorkflowTransitionResponse(
            entity_type="institution", entity_id=rec_id, publication_state=inst.publication_state, submitted_by=inst.submitted_by
        )

    def create_revision(self, *, entity_type: str, entity_id: uuid.UUID, body: RevisionCreateRequest, actor: User) -> RevisionResponse:
        if actor.role not in ("researcher", "reviewer", "admin"):
            raise AppError("FORBIDDEN", "Insufficient role", status_code=403)
        entity = self.repo.get_entity(entity_type, entity_id)
        if not entity or entity.publication_state != "published":
            raise AppError("NOT_FOUND_OR_NOT_PUBLISHED", "Published entity not found", status_code=404)
        now = datetime.now(timezone.utc)
        rev = EntityRevision(
            revision_id=uuid.uuid4(),
            entity_type=entity_type,
            entity_id=entity_id,
            proposed_changes=body.proposed_changes,
            revision_state="submitted",
            submitted_by=actor.user_id,
            submitted_at=now,
            source_url=body.source_url,
            reason=body.reason,
        )
        self.db.add(rev)
        self.db.flush()
        self.audit.log_event(
            actor_id=actor.user_id, actor_role=actor.role, action="SUBMIT",
            entity_type=f"{entity_type}_revision", entity_id=rev.revision_id,
            metadata={"target_entity_id": str(entity_id), "proposed_changes": body.proposed_changes, "reason": body.reason},
        )
        self.db.commit()
        return RevisionResponse(
            revision_id=rev.revision_id, entity_type=rev.entity_type, entity_id=rev.entity_id,
            proposed_changes=rev.proposed_changes, revision_state=rev.revision_state,
            submitted_by=rev.submitted_by, submitted_at=rev.submitted_at,
        )

    def transition_revision(self, *, revision_id: uuid.UUID, target_state: str, actor: User, reason: str) -> RevisionResponse:
        if actor.role not in ("reviewer", "admin"):
            raise AppError("FORBIDDEN", "Only reviewer or admin can approve/publish/reject revisions", status_code=403)
        rev = self.db.scalar(select(EntityRevision).where(EntityRevision.revision_id == revision_id).with_for_update())
        if not rev:
            raise AppError("NOT_FOUND", "Revision not found", status_code=404)
        if target_state in ("approved", "published") and rev.submitted_by == actor.user_id:
            raise AppError("TWO_PERSON_VIOLATION", "Submitter cannot approve or publish their own revision", status_code=403)

        now = datetime.now(timezone.utc)
        if target_state == "approved":
            if rev.revision_state != "submitted":
                raise AppError("INVALID_TRANSITION", f"Cannot approve from {rev.revision_state}", status_code=409)
            rev.revision_state = "approved"
            rev.approved_by = actor.user_id
            rev.approved_at = now
            act = "APPROVE"
        elif target_state == "published":
            if rev.revision_state != "approved" or not rev.approved_by:
                raise AppError("INVALID_TRANSITION", "Revision must be approved before publishing", status_code=409)
            entity = self.repo.get_entity(rev.entity_type, rev.entity_id)
            # Prevent an older revision from silently overwriting a newer published version
            newer_pub = self.db.scalar(
                select(EntityRevision).where(
                    EntityRevision.entity_type == rev.entity_type,
                    EntityRevision.entity_id == rev.entity_id,
                    EntityRevision.revision_state == "published",
                    EntityRevision.published_at > rev.submitted_at,
                )
            )
            if newer_pub is not None:
                raise AppError("STALE_REVISION_CONFLICT", "A newer revision was already published after this revision was submitted", status_code=409)
            for k, new_v in rev.proposed_changes.items():
                if hasattr(entity, k):
                    old_v = getattr(entity, k)
                    setattr(entity, k, new_v)
                    self.audit.log_change(
                        entity_type=rev.entity_type, entity_id=rev.entity_id, field_name=k,
                        old_value=None if old_v is None else str(old_v),
                        new_value=None if new_v is None else str(new_v),
                        changed_by=str(actor.user_id), reason=reason,
                    )
            rev.revision_state = "published"
            rev.published_at = now
            act = "PUBLISH"
        elif target_state == "rejected":
            if rev.revision_state != "submitted":
                raise AppError("INVALID_TRANSITION", f"Cannot reject from {rev.revision_state}", status_code=409)
            rev.revision_state = "rejected"
            act = "REJECT"
        else:
            raise AppError("INVALID_TRANSITION", f"Unsupported target state {target_state}", status_code=409)

        self.audit.log_event(
            actor_id=actor.user_id, actor_role=actor.role, action=act,
            entity_type=f"{rev.entity_type}_revision", entity_id=rev.revision_id,
            metadata={"target_entity_id": str(rev.entity_id), "reason": reason},
        )
        self.db.commit()
        return RevisionResponse(
            revision_id=rev.revision_id, entity_type=rev.entity_type, entity_id=rev.entity_id,
            proposed_changes=rev.proposed_changes, revision_state=rev.revision_state,
            submitted_by=rev.submitted_by, approved_by=rev.approved_by,
            submitted_at=rev.submitted_at, approved_at=rev.approved_at, published_at=rev.published_at,
        )

    def bulk_publish(self, *, body: BulkPublishRequest, actor: User) -> BulkPublishResponse:
        if actor.role != "admin":
            raise AppError("FORBIDDEN", "Only authorized admin owner may execute bulk publication", status_code=403)

        # Strong confirmation: require valid current_password or valid TOTP MFA code
        verified = False
        if body.current_password and verify_password(body.current_password, actor.password_hash):
            verified = True
        elif body.totp_code and actor.totp_secret_encrypted and verify_totp_code(actor.totp_secret_encrypted, body.totp_code):
            verified = True
        if not verified:
            raise AppError(
                "REAUTHENTICATION_REQUIRED",
                "Bulk publication requires valid current_password or TOTP MFA re-authentication",
                status_code=401,
            )

        results: list[WorkflowTransitionResponse] = []
        for item in body.items:
            res = self.transition(
                entity_type=item.entity_type,
                entity_id=item.entity_id,
                target_state="published",
                actor=actor,
                reason=f"[BULK_PUBLISH:{self.settings.governance_policy}] {body.reason}",
            )
            results.append(res)

        return BulkPublishResponse(
            published_count=len(results),
            governance_policy=self.settings.governance_policy,
            results=results,
        )
