"""
SynOPS360 API - DR Test Schemas
"""
from datetime import datetime
from uuid import UUID
from typing import List

from pydantic import BaseModel, Field

from syn360_api.models.dr_test import DRTestResult
from syn360_api.schemas.common import BaseSchema


class ActionItem(BaseModel):
    """Action item from DR test."""
    
    item: str
    owner: str | None = None
    due_date: datetime | None = None
    status: str = "OPEN"


class DRTestBase(BaseModel):
    """Base DR test schema."""
    
    title: str = Field(..., min_length=1, max_length=255)
    test_date: datetime
    scope: str = Field(..., min_length=1)
    test_type: str = Field(default="Tabletop", max_length=100)
    rto_target: int = Field(..., ge=0, description="RTO target in minutes")
    rpo_target: int = Field(..., ge=0, description="RPO target in minutes")


class DRTestCreate(DRTestBase):
    """DR test create schema."""
    
    rto_achieved: int | None = None
    rpo_achieved: int | None = None
    result: DRTestResult = DRTestResult.PASS
    findings: str | None = None
    action_items: List[ActionItem] | None = None
    participants: List[str] | None = None


class DRTestUpdate(BaseModel):
    """DR test update schema."""
    
    title: str | None = None
    test_date: datetime | None = None
    scope: str | None = None
    test_type: str | None = None
    rto_target: int | None = Field(default=None, ge=0)
    rpo_target: int | None = Field(default=None, ge=0)
    rto_achieved: int | None = Field(default=None, ge=0)
    rpo_achieved: int | None = Field(default=None, ge=0)
    result: DRTestResult | None = None
    findings: str | None = None
    action_items: List[ActionItem] | None = None
    participants: List[str] | None = None


class DRTestResponse(BaseSchema):
    """DR test response schema."""
    
    id: UUID
    org_id: UUID
    title: str
    test_date: datetime
    scope: str
    test_type: str
    rto_target: int
    rpo_target: int
    rto_achieved: int | None
    rpo_achieved: int | None
    rto_met: bool | None
    rpo_met: bool | None
    result: DRTestResult
    findings: str | None
    action_items: List[ActionItem] | None
    participants: List[str] | None
    conducted_by: UUID
    created_at: datetime
    updated_at: datetime
