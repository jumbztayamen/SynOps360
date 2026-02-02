"""
SynOPS360 API - Organization Model
"""
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, DateTime, Boolean, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from syn360_api.db import Base

if TYPE_CHECKING:
    from syn360_api.models.user import User
    from syn360_api.models.incident import Incident
    from syn360_api.models.change import Change
    from syn360_api.models.control import Control
    from syn360_api.models.evidence import Evidence
    from syn360_api.models.dr_test import DRTest
    from syn360_api.models.audit_log import AuditLog


class Organization(Base):
    """Organization model for multi-tenancy."""
    
    __tablename__ = "organizations"
    
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    
    # Relationships
    users: Mapped[list["User"]] = relationship(
        "User", back_populates="organization", cascade="all, delete-orphan"
    )
    incidents: Mapped[list["Incident"]] = relationship(
        "Incident", back_populates="organization", cascade="all, delete-orphan"
    )
    changes: Mapped[list["Change"]] = relationship(
        "Change", back_populates="organization", cascade="all, delete-orphan"
    )
    controls: Mapped[list["Control"]] = relationship(
        "Control", back_populates="organization", cascade="all, delete-orphan"
    )
    evidence_records: Mapped[list["Evidence"]] = relationship(
        "Evidence", back_populates="organization", cascade="all, delete-orphan"
    )
    dr_tests: Mapped[list["DRTest"]] = relationship(
        "DRTest", back_populates="organization", cascade="all, delete-orphan"
    )
    audit_logs: Mapped[list["AuditLog"]] = relationship(
        "AuditLog", back_populates="organization", cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Organization {self.name}>"
