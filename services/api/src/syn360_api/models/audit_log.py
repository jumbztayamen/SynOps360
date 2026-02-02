"""
SynOPS360 API - Audit Log Model
"""
import uuid
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import String, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from syn360_api.db import Base

if TYPE_CHECKING:
    from syn360_api.models.organization import Organization


class AuditAction(str, Enum):
    """Audit action types."""
    # Authentication
    LOGIN_SUCCESS = "LOGIN_SUCCESS"
    LOGIN_FAILED = "LOGIN_FAILED"
    LOGOUT = "LOGOUT"
    TOKEN_REFRESH = "TOKEN_REFRESH"
    
    # Incidents
    INCIDENT_CREATE = "INCIDENT_CREATE"
    INCIDENT_UPDATE = "INCIDENT_UPDATE"
    INCIDENT_DELETE = "INCIDENT_DELETE"
    INCIDENT_RESOLVE = "INCIDENT_RESOLVE"
    
    # Changes
    CHANGE_CREATE = "CHANGE_CREATE"
    CHANGE_UPDATE = "CHANGE_UPDATE"
    CHANGE_DELETE = "CHANGE_DELETE"
    CHANGE_APPROVE = "CHANGE_APPROVE"
    CHANGE_REJECT = "CHANGE_REJECT"
    
    # Controls
    CONTROL_CREATE = "CONTROL_CREATE"
    CONTROL_UPDATE = "CONTROL_UPDATE"
    CONTROL_DELETE = "CONTROL_DELETE"
    CONTROL_REVIEW = "CONTROL_REVIEW"
    
    # Evidence
    EVIDENCE_CREATE = "EVIDENCE_CREATE"
    EVIDENCE_UPDATE = "EVIDENCE_UPDATE"
    EVIDENCE_DELETE = "EVIDENCE_DELETE"
    
    # DR Tests
    DR_TEST_CREATE = "DR_TEST_CREATE"
    DR_TEST_UPDATE = "DR_TEST_UPDATE"
    DR_TEST_DELETE = "DR_TEST_DELETE"
    
    # Users
    USER_CREATE = "USER_CREATE"
    USER_UPDATE = "USER_UPDATE"
    USER_DELETE = "USER_DELETE"
    USER_ROLE_CHANGE = "USER_ROLE_CHANGE"


class AuditLog(Base):
    """Audit log model for tracking all sensitive actions."""
    
    __tablename__ = "audit_logs"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    
    # Actor
    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True  # Can be null for system actions
    )
    actor_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    actor_ip: Mapped[str | None] = mapped_column(String(45), nullable=True)  # IPv6 max length
    
    # Action
    action: Mapped[AuditAction] = mapped_column(
        SQLEnum(AuditAction), nullable=False
    )
    
    # Target entity
    entity_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    entity_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    
    # Additional metadata
    metadata: Mapped[dict | None] = mapped_column(JSONB, default=dict)
    
    # Timestamp (append-only, no updates)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    
    # Relationships
    organization: Mapped["Organization"] = relationship(
        "Organization", back_populates="audit_logs"
    )
    
    def __repr__(self) -> str:
        return f"<AuditLog {self.id}: {self.action}>"
