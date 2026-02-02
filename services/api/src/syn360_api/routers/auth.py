"""
SynOPS360 API - Auth Router
"""
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from slowapi import Limiter
from slowapi.util import get_remote_address

from syn360_api.config import get_settings
from syn360_api.db import get_db
from syn360_api.models.user import User
from syn360_api.models.organization import Organization
from syn360_api.schemas.auth import (
    LoginRequest,
    LoginResponse,
    TokenResponse,
    RefreshRequest,
    UserInfo,
)
from syn360_api.schemas.common import MessageResponse
from syn360_api.services.auth_service import AuthService
from syn360_api.services.audit_service import AuditService
from syn360_api.routers.deps import get_current_user, CurrentUser, get_client_ip

settings = get_settings()
router = APIRouter(prefix="/auth", tags=["Authentication"])

# Rate limiter for login endpoint
limiter = Limiter(key_func=get_remote_address)


@router.post("/login", response_model=LoginResponse)
@limiter.limit(f"{settings.rate_limit_login_attempts}/5minutes")
async def login(
    request: Request,
    login_data: LoginRequest,
    db: Session = Depends(get_db),
) -> LoginResponse:
    """
    Authenticate user and return tokens.
    
    Rate limited to prevent brute force attacks.
    """
    # Authenticate user
    user = AuthService.authenticate_user(
        db=db,
        email=login_data.email,
        password=login_data.password,
    )
    
    if not user:
        # Get default org for failed login audit
        default_org = db.query(Organization).first()
        if default_org:
            AuditService.log_login_failed(
                db=db,
                org_id=default_org.id,
                email=login_data.email,
                ip_address=get_client_ip(request),
            )
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    # Update last login
    AuthService.update_last_login(db, user)
    
    # Create tokens
    access_token = AuthService.create_access_token(
        user_id=user.id,
        org_id=user.org_id,
        role=user.role.value,
    )
    refresh_token = AuthService.create_refresh_token(user_id=user.id)
    
    # Get organization name
    org = db.query(Organization).filter(Organization.id == user.org_id).first()
    org_name = org.name if org else "Unknown"
    
    # Audit log
    AuditService.log_login_success(
        db=db,
        org_id=user.org_id,
        user_id=user.id,
        email=user.email,
        ip_address=get_client_ip(request),
    )
    
    return LoginResponse(
        user=UserInfo(
            id=user.id,
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            role=user.role,
            org_id=user.org_id,
            org_name=org_name,
        ),
        tokens=TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.access_token_expire_minutes * 60,
        ),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    refresh_data: RefreshRequest,
    db: Session = Depends(get_db),
) -> TokenResponse:
    """
    Refresh access token using refresh token.
    """
    payload = AuthService.decode_refresh_token(refresh_data.refresh_token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )
    
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )
    
    user = AuthService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    
    # Create new tokens
    access_token = AuthService.create_access_token(
        user_id=user.id,
        org_id=user.org_id,
        role=user.role.value,
    )
    new_refresh_token = AuthService.create_refresh_token(user_id=user.id)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        expires_in=settings.access_token_expire_minutes * 60,
    )


@router.get("/me", response_model=UserInfo)
async def get_me(
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserInfo:
    """
    Get current authenticated user info.
    """
    org = db.query(Organization).filter(
        Organization.id == current_user.org_id
    ).first()
    org_name = org.name if org else "Unknown"
    
    return UserInfo(
        id=current_user.id,
        email=current_user.email,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        role=current_user.role,
        org_id=current_user.org_id,
        org_name=org_name,
    )


@router.post("/logout", response_model=MessageResponse)
async def logout(
    current_user: CurrentUser = Depends(get_current_user),
) -> MessageResponse:
    """
    Logout user (client should discard tokens).
    
    Note: JWT tokens are stateless, so server-side logout is not fully enforced.
    For production, consider using a token blacklist with Redis.
    """
    return MessageResponse(message="Logged out successfully")
