"""SQLAlchemy model registry for Alembic autogenerate and application imports."""

from app.models.academics import (
    AdmissionCycle,
    Discipline,
    EligibilityRule,
    FeeComponent,
    FeeSchedule,
    Program,
    ProgramOffering,
    Scholarship,
)
from app.models.auth import AuditEvent, User, UserSession
from app.models.governance import ChangeLog, EntityRevision, FactVerification, Source
from app.models.institutions import (
    Campus,
    Department,
    Institution,
    InstitutionAffiliation,
    InstitutionAlias,
)
from app.models.regulatory import (
    AccreditationBody,
    ProgramAccreditation,
    Qualification,
    RecognitionRecord,
)

__all__ = [
    "AccreditationBody",
    "AdmissionCycle",
    "AuditEvent",
    "Campus",
    "ChangeLog",
    "Department",
    "Discipline",
    "EligibilityRule",
    "EntityRevision",
    "FactVerification",
    "FeeComponent",
    "FeeSchedule",
    "Institution",
    "InstitutionAffiliation",
    "InstitutionAlias",
    "Program",
    "ProgramAccreditation",
    "ProgramOffering",
    "Qualification",
    "RecognitionRecord",
    "Scholarship",
    "Source",
    "User",
    "UserSession",
]
