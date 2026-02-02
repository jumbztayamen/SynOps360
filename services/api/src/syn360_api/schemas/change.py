"""
SynOPS360 API - Change Schemas
"""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from syn360_api.models.change import ChangeStatus, CABStatus
from syn360_api.schemas.common import BaseSchema


class ChangeBase(BaseModel):
    """Base change schema."""
    
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    risk_score: int = Field(default=50, ge=0, le=100)
    risk_justification: str | None = None
    rollback_plan: str | None = None
    affected_services: str | None = None


class ChangeCreate(ChangeBase):
    """Change create schema."""
    
    window_start: datetime | None = None
    window_end: datetime | None = None


class ChangeUpdate(BaseModel):
    """Change update schema."""
    
    title: str | None = None
    description: str | None = None
    risk_score: int | None = Field(default=None, ge=0, le=100)
    risk_justification: str | None = None
    window_start: datetime | None = None
    window_end: datetime | None = None
    rollback_plan: str | None = None
    affected_services: str | None = None
    status: ChangeStatus | None = None


class CABApprovalRequest(BaseModel):
    """CAB approval/rejection request."""
    
    approved: bool
    notes: str | None = None


class ChangeResponse(BaseSchema):
    """Change response schema."""
    
    id: UUID
    org_id: UUID
    title: str
    description: str
    risk_score: int
    risk_justification: str | None
    risk_level: str
    window_start: datetime | None
    window_end: datetime | None
    rollback_plan: str | None
    affected_services: str | None
    status: ChangeStatus
    cab_status: CABStatus
    cab_notes: str | None
    cab_approved_by: UUID | None
    cab_approved_at: datetime | None
    created_by: UUID
    updated_by: UUID | None
    created_at: datetime
    updated_at: datetime
