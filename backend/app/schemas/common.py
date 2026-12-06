"""Shared provenance, pagination, and error schemas."""

from datetime import datetime
from typing import Literal
from pydantic import BaseModel


class ProvenanceRef(BaseModel):
    source_url: str | None = None
    retrieved_at: datetime | None = None
    provenance_status: Literal["verified", "source_unavailable", "source_inaccessible"] = "verified"


class CaveatItem(BaseModel):
    code: str
    severity: Literal["info", "warning"]
    message: str
