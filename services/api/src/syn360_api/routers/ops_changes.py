"""
SynOPS360 API - Changes Router
"""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from syn360_api.db import get_db
from syn360_api.models.change import Change, ChangeStatus, CABStatus
from syn360_api.schemas.change import (
    ChangeCreate,
    ChangeUpdate,
    ChangeResponse,
    CABApprovalRequest,
)
from syn360_api.schemas.common import PaginatedResponse, MessageResponse
from syn360_api.services.rbac_service import RBACService
from syn360_api.services.audit_service import AuditService
from syn360_api.services.risk_scoring import RiskScoringService, RiskAssessment
from syn360_api.routers.deps import get_current_user, CurrentUser

router = APIRouter(prefix="/ops/changes", tags=["Changes"])


@router.get("", response_model=PaginatedResponse[ChangeResponse])
async def list_changes(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status_filter: Optional[ChangeStatus] = Query(default=None, alias="status"),
    cab_status_filter: Optional[CABStatus] = Query(default=None, alias="cab_status"),
    search: Optional[str] = None,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[ChangeResponse]:
    """
    List changes with pagination and filters.
    """
    RBACService.check_permission(current_user.role, "changes:view")
    
    query = db.query(Change).filter(Change.org_id == current_user.org_id)
    
    # Apply filters
    if status_filter:
        query = query.filter(Change.status == status_filter)
    if cab_status_filter:
        query = query.filter(Change.cab_status == cab_status_filter)
    if search:
        query = query.filter(
            (Change.title.ilike(f"%{search}%")) |
            (Change.description.ilike(f"%{search}%"))
        )
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    changes = query.order_by(Change.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    # Convert to response
    items = [
        ChangeResponse(
            id=c.id,
            org_id=c.org_id,
            title=c.title,
            description=c.description,
            risk_score=c.risk_score,
            risk_justification=c.risk_justification,
            risk_level=c.risk_level,
            window_start=c.window_start,
            window_end=c.window_end,
            rollback_plan=c.rollback_plan,
            affected_services=c.affected_services,
            status=c.status,
            cab_status=c.cab_status,
            cab_notes=c.cab_notes,
            cab_approved_by=c.cab_approved_by,
            cab_approved_at=c.cab_approved_at,
            created_by=c.created_by,
            updated_by=c.updated_by,
            created_at=c.created_at,
            updated_at=c.updated_at,
        )
        for c in changes
    ]
    
    return PaginatedResponse.create(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=ChangeResponse, status_code=status.HTTP_201_CREATED)
async def create_change(
    change_data: ChangeCreate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChangeResponse:
    """
    Create a new change request.
    """
    RBACService.check_permission(current_user.role, "changes:create")
    
    change = Change(
        org_id=current_user.org_id,
        title=change_data.title,
        description=change_data.description,
        risk_score=change_data.risk_score,
        risk_justification=change_data.risk_justification,
        window_start=change_data.window_start,
        window_end=change_data.window_end,
        rollback_plan=change_data.rollback_plan,
        affected_services=change_data.affected_services,
        status=ChangeStatus.DRAFT,
        cab_status=CABStatus.PENDING,
        created_by=current_user.id,
    )
    
    db.add(change)
    db.commit()
    db.refresh(change)
    
    # Audit log
    AuditService.log_entity_create(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="change",
        entity_id=change.id,
        entity_data={"title": change.title, "risk_score": change.risk_score},
    )
    
    return ChangeResponse(
        id=change.id,
        org_id=change.org_id,
        title=change.title,
        description=change.description,
        risk_score=change.risk_score,
        risk_justification=change.risk_justification,
        risk_level=change.risk_level,
        window_start=change.window_start,
        window_end=change.window_end,
        rollback_plan=change.rollback_plan,
        affected_services=change.affected_services,
        status=change.status,
        cab_status=change.cab_status,
        cab_notes=change.cab_notes,
        cab_approved_by=change.cab_approved_by,
        cab_approved_at=change.cab_approved_at,
        created_by=change.created_by,
        updated_by=change.updated_by,
        created_at=change.created_at,
        updated_at=change.updated_at,
    )


@router.get("/risk-calculator", response_model=RiskAssessment)
async def calculate_risk(
    scope_score: int = Query(default=50, ge=0, le=100),
    complexity_score: int = Query(default=50, ge=0, le=100),
    has_rollback_plan: bool = Query(default=True),
    is_maintenance_window: bool = Query(default=True),
    has_testing: bool = Query(default=True),
    has_dependencies: bool = Query(default=False),
    affects_data: bool = Query(default=False),
    expected_downtime_minutes: int = Query(default=0, ge=0),
    current_user: CurrentUser = Depends(get_current_user),
) -> RiskAssessment:
    """
    Calculate risk score for a change using the risk scoring service.
    """
    return RiskScoringService.calculate_risk_score(
        scope_score=scope_score,
        complexity_score=complexity_score,
        has_rollback_plan=has_rollback_plan,
        is_maintenance_window=is_maintenance_window,
        has_testing=has_testing,
        has_dependencies=has_dependencies,
        affects_data=affects_data,
        expected_downtime_minutes=expected_downtime_minutes,
    )


@router.get("/{change_id}", response_model=ChangeResponse)
async def get_change(
    change_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChangeResponse:
    """
    Get a specific change by ID.
    """
    RBACService.check_permission(current_user.role, "changes:view")
    
    change = db.query(Change).filter(
        Change.id == change_id,
        Change.org_id == current_user.org_id,
    ).first()
    
    if not change:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Change not found",
        )
    
    return ChangeResponse(
        id=change.id,
        org_id=change.org_id,
        title=change.title,
        description=change.description,
        risk_score=change.risk_score,
        risk_justification=change.risk_justification,
        risk_level=change.risk_level,
        window_start=change.window_start,
        window_end=change.window_end,
        rollback_plan=change.rollback_plan,
        affected_services=change.affected_services,
        status=change.status,
        cab_status=change.cab_status,
        cab_notes=change.cab_notes,
        cab_approved_by=change.cab_approved_by,
        cab_approved_at=change.cab_approved_at,
        created_by=change.created_by,
        updated_by=change.updated_by,
        created_at=change.created_at,
        updated_at=change.updated_at,
    )


@router.patch("/{change_id}", response_model=ChangeResponse)
async def update_change(
    change_id: UUID,
    update_data: ChangeUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChangeResponse:
    """
    Update a change request.
    """
    RBACService.check_permission(current_user.role, "changes:update")
    
    change = db.query(Change).filter(
        Change.id == change_id,
        Change.org_id == current_user.org_id,
    ).first()
    
    if not change:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Change not found",
        )
    
    # Track changes
    changes_dict = {}
    
    # Update fields
    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        if hasattr(change, field):
            old_value = getattr(change, field)
            if old_value != value:
                changes_dict[field] = {"old": str(old_value), "new": str(value)}
            setattr(change, field, value)
    
    change.updated_by = current_user.id
    change.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(change)
    
    # Audit log
    if changes_dict:
        AuditService.log_entity_update(
            db=db,
            org_id=current_user.org_id,
            user_id=current_user.id,
            email=current_user.email,
            entity_type="change",
            entity_id=change.id,
            changes=changes_dict,
        )
    
    return ChangeResponse(
        id=change.id,
        org_id=change.org_id,
        title=change.title,
        description=change.description,
        risk_score=change.risk_score,
        risk_justification=change.risk_justification,
        risk_level=change.risk_level,
        window_start=change.window_start,
        window_end=change.window_end,
        rollback_plan=change.rollback_plan,
        affected_services=change.affected_services,
        status=change.status,
        cab_status=change.cab_status,
        cab_notes=change.cab_notes,
        cab_approved_by=change.cab_approved_by,
        cab_approved_at=change.cab_approved_at,
        created_by=change.created_by,
        updated_by=change.updated_by,
        created_at=change.created_at,
        updated_at=change.updated_at,
    )


@router.post("/{change_id}/cab-approval", response_model=ChangeResponse)
async def cab_approval(
    change_id: UUID,
    approval_data: CABApprovalRequest,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ChangeResponse:
    """
    Approve or reject a change request (CAB action).
    """
    RBACService.check_permission(current_user.role, "changes:approve")
    
    change = db.query(Change).filter(
        Change.id == change_id,
        Change.org_id == current_user.org_id,
    ).first()
    
    if not change:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Change not found",
        )
    
    if change.cab_status not in [CABStatus.PENDING, CABStatus.DEFERRED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Change is not pending CAB approval",
        )
    
    if approval_data.approved:
        change.cab_status = CABStatus.APPROVED
        change.status = ChangeStatus.APPROVED
    else:
        change.cab_status = CABStatus.REJECTED
        change.status = ChangeStatus.REJECTED
    
    change.cab_notes = approval_data.notes
    change.cab_approved_by = current_user.id
    change.cab_approved_at = datetime.utcnow()
    change.updated_by = current_user.id
    change.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(change)
    
    # Audit log
    AuditService.log_change_approval(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        change_id=change.id,
        approved=approval_data.approved,
        notes=approval_data.notes,
    )
    
    return ChangeResponse(
        id=change.id,
        org_id=change.org_id,
        title=change.title,
        description=change.description,
        risk_score=change.risk_score,
        risk_justification=change.risk_justification,
        risk_level=change.risk_level,
        window_start=change.window_start,
        window_end=change.window_end,
        rollback_plan=change.rollback_plan,
        affected_services=change.affected_services,
        status=change.status,
        cab_status=change.cab_status,
        cab_notes=change.cab_notes,
        cab_approved_by=change.cab_approved_by,
        cab_approved_at=change.cab_approved_at,
        created_by=change.created_by,
        updated_by=change.updated_by,
        created_at=change.created_at,
        updated_at=change.updated_at,
    )


@router.delete("/{change_id}", response_model=MessageResponse)
async def delete_change(
    change_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """
    Delete a change request.
    """
    RBACService.check_permission(current_user.role, "changes:delete")
    
    change = db.query(Change).filter(
        Change.id == change_id,
        Change.org_id == current_user.org_id,
    ).first()
    
    if not change:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Change not found",
        )
    
    # Audit log before delete
    AuditService.log_entity_delete(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="change",
        entity_id=change.id,
    )
    
    db.delete(change)
    db.commit()
    
    return MessageResponse(message="Change deleted successfully")
