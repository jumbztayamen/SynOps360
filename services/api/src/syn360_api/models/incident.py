"""
SynOPS360 API - Incident Model
"""
import uuid
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING

from sqlalchemy import String, DateTime, Text, ForeignKey, Enum as SQLEnum, Integer
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from syn360_api.db import Base

if TYPE_CHECKING:
    from syn360_api.models.organization import Organization


class IncidentSeverity(str, Enum):
    """Incident severity levels."""
    SEV0 = "SEV0"  # Critical - Complete outage
    SEV1 = "SEV1"  # High - Major impact
    SEV2 = "SEV2"  # Medium - Moderate impact
    SEV3 = "SEV3"  # Low - Minor impact
    SEV4 = "SEV4"  # Informational


class IncidentStatus(str, Enum):
    """Incident status."""
    OPEN = "OPEN"
    INVESTIGATING = "INVESTIGATING"
    IDENTIFIED = "IDENTIFIED"
    MONITORING = "MONITORING"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


class Incident(Base):
    """Incident model for ITSM tracking."""
    
    __tablename__ = "incidents"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[IncidentSeverity] = mapped_column(
        SQLEnum(IncidentSeverity), default=IncidentSeverity.SEV3, nullable=False
    )
    status: Mapped[IncidentStatus] = mapped_column(
        SQLEnum(IncidentStatus), default=IncidentStatus.OPEN, nullable=False
    )
    service: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # Timeline
    started_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    # Timeline notes as JSON array
    timeline_notes: Mapped[dict | None] = mapped_column(JSONB, default=list)
    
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
        "Organization", back_populates="incidents"
    )
    
    @property
    def mttr_minutes(self) -> int | None:
        """Calculate Mean Time To Recovery in minutes."""
        if self.resolved_at and self.started_at:
            delta = self.resolved_at - self.started_at
            return int(delta.total_seconds() / 60)
        return None
    
    def __repr__(self) -> str:
        return f"<Incident {self.id}: {self.title}>"
