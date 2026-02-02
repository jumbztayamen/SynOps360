"""
SynOPS360 API - Directory Router
"""
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from syn360_api.db import get_db
from syn360_api.models.user import User, UserRole
from syn360_api.schemas.user import DirectoryUserResponse, UserCreate, UserUpdate, UserResponse
from syn360_api.schemas.common import PaginatedResponse, MessageResponse
from syn360_api.services.auth_service import AuthService
from syn360_api.services.rbac_service import RBACService
from syn360_api.services.audit_service import AuditService
from syn360_api.routers.deps import get_current_user, CurrentUser

router = APIRouter(prefix="/directory", tags=["Directory"])


@router.get("", response_model=PaginatedResponse[DirectoryUserResponse])
async def list_directory(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    role: Optional[UserRole] = None,
    is_active: Optional[bool] = None,
    search: Optional[str] = None,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[DirectoryUserResponse]:
    """
    List users in the directory.
    """
    RBACService.check_permission(current_user.role, "directory:view")
    
    query = db.query(User).filter(User.org_id == current_user.org_id)
    
    if role:
        query = query.filter(User.role == role)
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    if search:
        query = query.filter(
            (User.email.ilike(f"%{search}%")) |
            (User.first_name.ilike(f"%{search}%")) |
            (User.last_name.ilike(f"%{search}%"))
        )
    
    total = query.count()
    users = query.order_by(User.last_name, User.first_name).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = [
        DirectoryUserResponse(
            id=u.id,
            email=u.email,
            first_name=u.first_name,
            last_name=u.last_name,
            role=u.role,
            is_active=u.is_active,
            syn_id=u.syn_id,
            last_login=u.last_login,
        )
        for u in users
    ]
    
    return PaginatedResponse.create(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    """
    Get a specific user by ID.
    """
    RBACService.check_permission(current_user.role, "users:view")
    
    user = db.query(User).filter(
        User.id == user_id,
        User.org_id == current_user.org_id,
    ).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    return UserResponse(
        id=user.id,
        org_id=user.org_id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        role=user.role,
        is_active=user.is_active,
        is_verified=user.is_verified,
        last_login=user.last_login,
        syn_id=user.syn_id,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    """
    Create a new user (SUPERADMIN only).
    """
    RBACService.check_permission(current_user.role, "users:create")
    
    # Check if email already exists
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )
    
    user = User(
        org_id=user_data.org_id or current_user.org_id,
        email=user_data.email,
        password_hash=AuthService.hash_password(user_data.password),
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        role=user_data.role,
        is_active=True,
        is_verified=True,  # Auto-verify in demo
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    AuditService.log_entity_create(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="user",
        entity_id=user.id,
        entity_data={"email": user.email, "role": user.role.value},
    )
    
    return UserResponse(
        id=user.id,
        org_id=user.org_id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        role=user.role,
        is_active=user.is_active,
        is_verified=user.is_verified,
        last_login=user.last_login,
        syn_id=user.syn_id,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    update_data: UserUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    """
    Update a user (SUPERADMIN only).
    """
    RBACService.check_permission(current_user.role, "users:update")
    
    user = db.query(User).filter(
        User.id == user_id,
        User.org_id == current_user.org_id,
    ).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    # Track role change
    old_role = user.role
    
    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        if hasattr(user, field):
            setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    # Log role change specifically
    if "role" in update_dict and old_role != user.role:
        AuditService.log(
            db=db,
            org_id=current_user.org_id,
            action=AuditService.log.__self__.__class__.__dict__,  # Simplified
            actor_user_id=current_user.id,
            actor_email=current_user.email,
            entity_type="user",
            entity_id=user.id,
            metadata={"old_role": old_role.value, "new_role": user.role.value},
        )
    else:
        AuditService.log_entity_update(
            db=db,
            org_id=current_user.org_id,
            user_id=current_user.id,
            email=current_user.email,
            entity_type="user",
            entity_id=user.id,
        )
    
    return UserResponse(
        id=user.id,
        org_id=user.org_id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        role=user.role,
        is_active=user.is_active,
        is_verified=user.is_verified,
        last_login=user.last_login,
        syn_id=user.syn_id,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.delete("/{user_id}", response_model=MessageResponse)
async def delete_user(
    user_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """
    Delete a user (SUPERADMIN only).
    """
    RBACService.check_permission(current_user.role, "users:delete")
    
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete yourself",
        )
    
    user = db.query(User).filter(
        User.id == user_id,
        User.org_id == current_user.org_id,
    ).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    AuditService.log_entity_delete(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="user",
        entity_id=user.id,
    )
    
    db.delete(user)
    db.commit()
    
    return MessageResponse(message="User deleted successfully")
