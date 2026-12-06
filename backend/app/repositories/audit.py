"""Append-only audit_events and change_log repository."""

import uuid
from sqlalchemy.orm import Session

from app.models.auth import AuditEvent
from app.models.governance import ChangeLog


class AuditRepository:
    def __init__(self, db: Session):
        self.db = db

    def log_event(
        self,
        *,
        actor_id: uuid.UUID | None,
        actor_role: str,
        action: str,
        entity_type: str | None = None,
        entity_id: uuid.UUID | None = None,
        ip_hash: str | None = None,
        user_agent: str | None = None,
        metadata: dict | None = None,
    ) -> AuditEvent:
        evt = AuditEvent(
            event_id=uuid.uuid4(),
            actor_id=actor_id,
            actor_role=actor_role,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            ip_hash=ip_hash,
            user_agent=user_agent,
            event_metadata=metadata,
        )
        self.db.add(evt)
        self.db.flush()
        return evt

    def log_change(
        self,
        *,
        entity_type: str,
        entity_id: uuid.UUID,
        field_name: str,
        old_value: str | None,
        new_value: str | None,
        changed_by: str,
        reason: str,
    ) -> ChangeLog:
        row = ChangeLog(
            change_id=uuid.uuid4(),
            entity_type=entity_type,
            entity_id=entity_id,
            field_name=field_name,
            old_value=old_value,
            new_value=new_value,
            changed_by=changed_by,
            reason=reason,
        )
        self.db.add(row)
        self.db.flush()
        return row
