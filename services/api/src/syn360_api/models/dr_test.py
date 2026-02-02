"""
SynOPS360 API - DR Test Model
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


class DRTestResult(str, Enum):
    """DR test result."""
    PASS = "PASS"
    FAIL = "FAIL"
    PARTIAL = "PARTIAL"
    CANCELLED = "CANCELLED"


class DRTest(Base):
    """Disaster Recovery / BCP test model."""
    
    __tablename__ = "dr_tests"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    org_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    
    # Test details
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    test_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    scope: Mapped[str] = mapped_column(Text, nullable=False)
    test_type: Mapped[str] = mapped_column(String(100), default="Tabletop")  # Tabletop, Simulation, Full
    
    # RTO/RPO targets and actuals (in minutes)
    rto_target: Mapped[int] = mapped_column(Integer, nullable=False)  # Minutes
    rpo_target: Mapped[int] = mapped_column(Integer, nullable=False)  # Minutes
    rto_achieved: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rpo_achieved: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    # Results
    result: Mapped[DRTestResult] = mapped_column(
        SQLEnum(DRTestResult), default=DRTestResult.PASS, nullable=False
    )
    findings: Mapped[str | None] = mapped_column(Text, nullable=True)
    action_items: Mapped[dict | None] = mapped_column(JSONB, default=list)
    
    # Participants
    participants: Mapped[dict | None] = mapped_column(JSONB, default=list)
    
    # Metadata
    conducted_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    
    # Relationships
    organization: Mapped["Organization"] = relationship(
        "Organization", back_populates="dr_tests"
    )
    
    @property
    def rto_met(self) -> bool | None:
        """Check if RTO target was met."""
        if self.rto_achieved is None:
            return None
        return self.rto_achieved <= self.rto_target
    
    @property
    def rpo_met(self) -> bool | None:
        """Check if RPO target was met."""
        if self.rpo_achieved is None:
            return None
        return self.rpo_achieved <= self.rpo_target
    
    def __repr__(self) -> str:
        return f"<DRTest {self.id}: {self.title}>"
