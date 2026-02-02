"""
SynOPS360 API - Evidence Schemas
"""
from datetime import datetime
from uuid import UUID
from typing import List

from pydantic import BaseModel, Field

from syn360_api.schemas.common import BaseSchema


class EvidenceBase(BaseModel):
    """Base evidence schema."""
    
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    category: str = Field(default="General", max_length=100)


class EvidenceCreate(EvidenceBase):
    """Evidence create schema."""
    
    control_id: UUID | None = None
    file_name: str | None = None
    file_type: str | None = None
    file_size: int | None = None
    file_hash: str | None = None
    tags: List[str] | None = None
    valid_from: datetime | None = None
    valid_until: datetime | None = None


class EvidenceUpdate(BaseModel):
    """Evidence update schema."""
    
    title: str | None = None
    description: str | None = None
    category: str | None = None
    control_id: UUID | None = None
    tags: List[str] | None = None
    valid_from: datetime | None = None
    valid_until: datetime | None = None


class EvidenceResponse(BaseSchema):
    """Evidence response schema."""
    
    id: UUID
    org_id: UUID
    title: str
    description: str | None
    control_id: UUID | None
    file_name: str | None
    file_type: str | None
    file_size: int | None
    file_hash: str | None
    storage_reference: str | None
    category: str
    tags: List[str] | None
    valid_from: datetime | None
    valid_until: datetime | None
    is_valid: bool
    uploaded_by: UUID
    created_at: datetime
    updated_at: datetime
