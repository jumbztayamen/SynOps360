"""
SynOPS360 API - Organization Schemas
"""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from syn360_api.schemas.common import BaseSchema


class OrganizationBase(BaseModel):
    """Base organization schema."""
    
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=100)
    description: str | None = None


class OrganizationCreate(OrganizationBase):
    """Organization create schema."""
    pass


class OrganizationResponse(BaseSchema):
    """Organization response schema."""
    
    id: UUID
    name: str
    slug: str
    description: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
