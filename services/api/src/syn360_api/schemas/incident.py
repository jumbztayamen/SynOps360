"""
SynOPS360 API - Incident Schemas
"""
from datetime import datetime
from uuid import UUID
from typing import List

from pydantic import BaseModel, Field

from syn360_api.models.incident import IncidentSeverity, IncidentStatus
from syn360_api.schemas.common import BaseSchema


class TimelineNote(BaseModel):
    """Timeline note for incident tracking."""
    
    timestamp: datetime
    author: str
    note: str


class IncidentBase(BaseModel):
    """Base incident schema."""
    
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    severity: IncidentSeverity = IncidentSeverity.SEV3
    service: str = Field(..., min_length=1, max_length=100)


class IncidentCreate(IncidentBase):
    """Incident create schema."""
    
    started_at: datetime


class IncidentUpdate(BaseModel):
    """Incident update schema."""
    
    title: str | None = None
    description: str | None = None
    severity: IncidentSeverity | None = None
    status: IncidentStatus | None = None
    service: str | None = None
    resolved_at: datetime | None = None
    timeline_notes: List[TimelineNote] | None = None


class IncidentResponse(BaseSchema):
    """Incident response schema."""
    
    id: UUID
    org_id: UUID
    title: str
    description: str
    severity: IncidentSeverity
    status: IncidentStatus
    service: str
    started_at: datetime
    resolved_at: datetime | None
    timeline_notes: List[TimelineNote] | None
    created_by: UUID
    updated_by: UUID | None
    created_at: datetime
    updated_at: datetime
    mttr_minutes: int | None = None
