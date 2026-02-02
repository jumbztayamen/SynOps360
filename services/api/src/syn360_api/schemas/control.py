"""
SynOPS360 API - Control Schemas
"""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from syn360_api.models.control import ControlStatus
from syn360_api.schemas.common import BaseSchema


class ControlBase(BaseModel):
    """Base control schema."""
    
    control_id: str = Field(..., min_length=1, max_length=50)
    name: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1, max_length=100)
    framework: str = Field(default="Internal", max_length=100)


class ControlCreate(ControlBase):
    """Control create schema."""
    
    owner_id: UUID | None = None
    owner_name: str | None = None
    status: ControlStatus = ControlStatus.UNDER_REVIEW
    next_review_date: datetime | None = None


class ControlUpdate(BaseModel):
    """Control update schema."""
    
    control_id: str | None = None
    name: str | None = None
    description: str | None = None
    category: str | None = None
    framework: str | None = None
    owner_id: UUID | None = None
    owner_name: str | None = None
    status: ControlStatus | None = None
    next_review_date: datetime | None = None
    review_notes: str | None = None


class ControlReviewRequest(BaseModel):
    """Control review request."""
    
    status: ControlStatus
    notes: str | None = None
    next_review_date: datetime | None = None


class ControlResponse(BaseSchema):
    """Control response schema."""
    
    id: UUID
    org_id: UUID
    control_id: str
    name: str
    description: str
    category: str
    framework: str
    owner_id: UUID | None
    owner_name: str | None
    status: ControlStatus
    last_reviewed_at: datetime | None
    last_reviewed_by: UUID | None
    next_review_date: datetime | None
    review_notes: str | None
    created_by: UUID
    created_at: datetime
    updated_at: datetime
