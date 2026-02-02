"""
SynOPS360 API - Change Model
"""
import uuid
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import String, DateTime, Text, ForeignKey, Enum as SQLEnum, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from syn360_api.db import Base

if TYPE_CHECKING:
    from syn360_api.models.organization import Organization


class ChangeStatus(str, Enum):
    """Change request status."""
    DRAFT = "DRAFT"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    SCHEDULED = "SCHEDULED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"
    CANCELLED = "CANCELLED"


class CABStatus(str, Enum):
    """Change Advisory Board status."""
    NOT_REQUIRED = "NOT_REQUIRED"
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    DEFERRED = "DEFERRED"


class Change(Base):
    """Change request model for ITSM tracking."""
    
    __tablename__ = "changes"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Risk assessment
    risk_score: Mapped[int] = mapped_column(Integer, default=50)  # 0-100
    risk_justification: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Change window
    window_start: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    window_end: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Planning
    rollback_plan: Mapped[str | None] = mapped_column(Text, nullable=True)
    affected_services: Mapped[str | None] = mapped_column(String(500), nullable=True)
    
    # Status tracking
    status: Mapped[ChangeStatus] = mapped_column(
        SQLEnum(ChangeStatus), default=ChangeStatus.DRAFT, nullable=False
    )
    cab_status: Mapped[CABStatus] = mapped_column(
        SQLEnum(CABStatus), default=CABStatus.PENDING, nullable=False
    )
    cab_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    cab_approved_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )
    cab_approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Metadata
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    updated_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    
    # Relationships
    organization: Mapped["Organization"] = relationship(
        "Organization", back_populates="changes"
    )
    
    @property
    def risk_level(self) -> str:
        """Get risk level based on score."""
        if self.risk_score >= 80:
            return "CRITICAL"
        elif self.risk_score >= 60:
            return "HIGH"
        elif self.risk_score >= 40:
            return "MEDIUM"
        elif self.risk_score >= 20:
            return "LOW"
        return "MINIMAL"
    
    def __repr__(self) -> str:
        return f"<Change {self.id}: {self.title}>"
