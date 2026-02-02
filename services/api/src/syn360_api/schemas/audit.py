"""
SynOPS360 API - Audit Log Schemas
"""
from datetime import datetime
from uuid import UUID
from typing import Any, Dict

from pydantic import BaseModel

from syn360_api.models.audit_log import AuditAction
from syn360_api.schemas.common import BaseSchema


class AuditLogFilter(BaseModel):
    """Audit log filter parameters."""
    
    actor_user_id: UUID | None = None
    action: AuditAction | None = None
    entity_type: str | None = None
    entity_id: UUID | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None


class AuditLogResponse(BaseSchema):
    """Audit log response schema."""
    
    id: UUID
    org_id: UUID
    actor_user_id: UUID | None
    actor_email: str | None
    actor_ip: str | None
    action: AuditAction
    entity_type: str | None
    entity_id: UUID | None
    metadata: Dict[str, Any] | None
    timestamp: datetime
