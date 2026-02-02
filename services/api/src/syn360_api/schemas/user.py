"""
SynOPS360 API - User Schemas
"""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from syn360_api.models.user import UserRole
from syn360_api.schemas.common import BaseSchema


class UserBase(BaseModel):
    """Base user schema."""
    
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    role: UserRole = UserRole.VIEWER


class UserCreate(UserBase):
    """User create schema."""
    
    password: str = Field(..., min_length=8)
    org_id: UUID | None = None  # Optional, defaults to creator's org


class UserUpdate(BaseModel):
    """User update schema."""
    
    first_name: str | None = None
    last_name: str | None = None
    role: UserRole | None = None
    is_active: bool | None = None


class UserResponse(BaseSchema):
    """User response schema."""
    
    id: UUID
    org_id: UUID
    email: str
    first_name: str
    last_name: str
    role: UserRole
    is_active: bool
    is_verified: bool
    last_login: datetime | None
    syn_id: str | None
    created_at: datetime
    updated_at: datetime
    
    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"


class DirectoryUserResponse(BaseSchema):
    """Simplified user response for directory listing."""
    
    id: UUID
    email: str
    first_name: str
    last_name: str
    role: UserRole
    is_active: bool
    syn_id: str | None
    last_login: datetime | None
