"""
SynOPS360 API - Auth Schemas
"""
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from syn360_api.models.user import UserRole


class LoginRequest(BaseModel):
    """Login request schema."""
    
    email: EmailStr
    password: str = Field(..., min_length=8)


class TokenResponse(BaseModel):
    """Token response schema."""
    
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds


class UserInfo(BaseModel):
    """User info included in login response."""
    
    id: UUID
    email: str
    first_name: str
    last_name: str
    role: UserRole
    org_id: UUID
    org_name: str
    
    class Config:
        from_attributes = True


class LoginResponse(BaseModel):
    """Login response schema."""
    
    user: UserInfo
    tokens: TokenResponse


class RefreshRequest(BaseModel):
    """Token refresh request schema."""
    
    refresh_token: str
