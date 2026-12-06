"""Publication workflow entity lookup repository."""

import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.academics import (
    AdmissionCycle,
    EligibilityRule,
    FeeSchedule,
    Program,
    ProgramOffering,
    Scholarship,
)
from app.models.institutions import Campus, Institution, InstitutionAffiliation
from app.models.regulatory import ProgramAccreditation, Qualification

PUBLISHABLE_MODELS = {
    "institution": (Institution, "record_id"),
    "campus": (Campus, "record_id"),
    "affiliation": (InstitutionAffiliation, "affiliation_id"),
    "program": (Program, "program_id"),
    "program_offering": (ProgramOffering, "offering_id"),
    "eligibility_rule": (EligibilityRule, "rule_id"),
    "admission_cycle": (AdmissionCycle, "cycle_id"),
    "fee_schedule": (FeeSchedule, "schedule_id"),
    "scholarship": (Scholarship, "scholarship_id"),
    "program_accreditation": (ProgramAccreditation, "record_id"),
    "qualification": (Qualification, "record_id"),
}


class PublicationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_entity(self, entity_type: str, entity_id: uuid.UUID):
        entry = PUBLISHABLE_MODELS.get(entity_type)
        if not entry:
            return None
        model, pk_col = entry
        return self.db.scalar(select(model).where(getattr(model, pk_col) == entity_id))
