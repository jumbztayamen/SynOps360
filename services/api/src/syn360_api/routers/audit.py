"""
SynOPS360 API - Audit Router
"""
from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from syn360_api.db import get_db
from syn360_api.models.audit_log import AuditLog, AuditAction
from syn360_api.schemas.audit import AuditLogResponse, AuditLogFilter
from syn360_api.schemas.common import PaginatedResponse
from syn360_api.services.rbac_service import RBACService
from syn360_api.routers.deps import get_current_user, CurrentUser

router = APIRouter(prefix="/audit", tags=["Audit"])


@router.get("", response_model=PaginatedResponse[AuditLogResponse])
async def list_audit_logs(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    actor_user_id: Optional[UUID] = None,
    action: Optional[AuditAction] = None,
    entity_type: Optional[str] = None,
    entity_id: Optional[UUID] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[AuditLogResponse]:
    """
    List audit logs with filters.
    
    Requires audit:view permission.
    """
    RBACService.check_permission(current_user.role, "audit:view")
    
    query = db.query(AuditLog).filter(AuditLog.org_id == current_user.org_id)
    
    # Apply filters
    if actor_user_id:
        query = query.filter(AuditLog.actor_user_id == actor_user_id)
    if action:
        query = query.filter(AuditLog.action == action)
    if entity_type:
        query = query.filter(AuditLog.entity_type == entity_type)
    if entity_id:
        query = query.filter(AuditLog.entity_id == entity_id)
    if start_date:
        query = query.filter(AuditLog.timestamp >= start_date)
    if end_date:
        query = query.filter(AuditLog.timestamp <= end_date)
    
    # Get total count
    total = query.count()
    
    # Apply pagination (most recent first)
    logs = query.order_by(AuditLog.timestamp.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = [
        AuditLogResponse(
            id=log.id,
            org_id=log.org_id,
            actor_user_id=log.actor_user_id,
            actor_email=log.actor_email,
            actor_ip=log.actor_ip,
            action=log.action,
            entity_type=log.entity_type,
            entity_id=log.entity_id,
            metadata=log.metadata,
            timestamp=log.timestamp,
        )
        for log in logs
    ]
    
    return PaginatedResponse.create(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/actions", response_model=list[str])
async def list_action_types(
    current_user: CurrentUser = Depends(get_current_user),
) -> list[str]:
    """
    Get list of all audit action types.
    """
    RBACService.check_permission(current_user.role, "audit:view")
    return [action.value for action in AuditAction]


@router.get("/entity-types", response_model=list[str])
async def list_entity_types(
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[str]:
    """
    Get list of entity types in audit logs.
    """
    RBACService.check_permission(current_user.role, "audit:view")
    
    result = db.query(AuditLog.entity_type).filter(
        AuditLog.org_id == current_user.org_id,
        AuditLog.entity_type.isnot(None),
    ).distinct().all()
    
    return [r[0] for r in result if r[0]]
