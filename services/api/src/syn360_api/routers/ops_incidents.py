"""
SynOPS360 API - Incidents Router
"""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from syn360_api.db import get_db
from syn360_api.models.incident import Incident, IncidentSeverity, IncidentStatus
from syn360_api.schemas.incident import (
    IncidentCreate,
    IncidentUpdate,
    IncidentResponse,
)
from syn360_api.schemas.common import PaginatedResponse, MessageResponse
from syn360_api.services.rbac_service import RBACService
from syn360_api.services.audit_service import AuditService
from syn360_api.routers.deps import get_current_user, CurrentUser

router = APIRouter(prefix="/ops/incidents", tags=["Incidents"])


@router.get("", response_model=PaginatedResponse[IncidentResponse])
async def list_incidents(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status_filter: Optional[IncidentStatus] = Query(default=None, alias="status"),
    severity_filter: Optional[IncidentSeverity] = Query(default=None, alias="severity"),
    service: Optional[str] = None,
    search: Optional[str] = None,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[IncidentResponse]:
    """
    List incidents with pagination and filters.
    """
    RBACService.check_permission(current_user.role, "incidents:view")
    
    query = db.query(Incident).filter(Incident.org_id == current_user.org_id)
    
    # Apply filters
    if status_filter:
        query = query.filter(Incident.status == status_filter)
    if severity_filter:
        query = query.filter(Incident.severity == severity_filter)
    if service:
        query = query.filter(Incident.service.ilike(f"%{service}%"))
    if search:
        query = query.filter(
            (Incident.title.ilike(f"%{search}%")) |
            (Incident.description.ilike(f"%{search}%"))
        )
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    incidents = query.order_by(Incident.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    # Convert to response
    items = [
        IncidentResponse(
            id=i.id,
            org_id=i.org_id,
            title=i.title,
            description=i.description,
            severity=i.severity,
            status=i.status,
            service=i.service,
            started_at=i.started_at,
            resolved_at=i.resolved_at,
            timeline_notes=i.timeline_notes,
            created_by=i.created_by,
            updated_by=i.updated_by,
            created_at=i.created_at,
            updated_at=i.updated_at,
            mttr_minutes=i.mttr_minutes,
        )
        for i in incidents
    ]
    
    return PaginatedResponse.create(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=IncidentResponse, status_code=status.HTTP_201_CREATED)
async def create_incident(
    incident_data: IncidentCreate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IncidentResponse:
    """
    Create a new incident.
    """
    RBACService.check_permission(current_user.role, "incidents:create")
    
    incident = Incident(
        org_id=current_user.org_id,
        title=incident_data.title,
        description=incident_data.description,
        severity=incident_data.severity,
        status=IncidentStatus.OPEN,
        service=incident_data.service,
        started_at=incident_data.started_at,
        created_by=current_user.id,
    )
    
    db.add(incident)
    db.commit()
    db.refresh(incident)
    
    # Audit log
    AuditService.log_entity_create(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="incident",
        entity_id=incident.id,
        entity_data={"title": incident.title, "severity": incident.severity.value},
    )
    
    return IncidentResponse(
        id=incident.id,
        org_id=incident.org_id,
        title=incident.title,
        description=incident.description,
        severity=incident.severity,
        status=incident.status,
        service=incident.service,
        started_at=incident.started_at,
        resolved_at=incident.resolved_at,
        timeline_notes=incident.timeline_notes,
        created_by=incident.created_by,
        updated_by=incident.updated_by,
        created_at=incident.created_at,
        updated_at=incident.updated_at,
        mttr_minutes=incident.mttr_minutes,
    )


@router.get("/{incident_id}", response_model=IncidentResponse)
async def get_incident(
    incident_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IncidentResponse:
    """
    Get a specific incident by ID.
    """
    RBACService.check_permission(current_user.role, "incidents:view")
    
    incident = db.query(Incident).filter(
        Incident.id == incident_id,
        Incident.org_id == current_user.org_id,
    ).first()
    
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found",
        )
    
    return IncidentResponse(
        id=incident.id,
        org_id=incident.org_id,
        title=incident.title,
        description=incident.description,
        severity=incident.severity,
        status=incident.status,
        service=incident.service,
        started_at=incident.started_at,
        resolved_at=incident.resolved_at,
        timeline_notes=incident.timeline_notes,
        created_by=incident.created_by,
        updated_by=incident.updated_by,
        created_at=incident.created_at,
        updated_at=incident.updated_at,
        mttr_minutes=incident.mttr_minutes,
    )


@router.patch("/{incident_id}", response_model=IncidentResponse)
async def update_incident(
    incident_id: UUID,
    update_data: IncidentUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IncidentResponse:
    """
    Update an incident.
    """
    RBACService.check_permission(current_user.role, "incidents:update")
    
    incident = db.query(Incident).filter(
        Incident.id == incident_id,
        Incident.org_id == current_user.org_id,
    ).first()
    
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found",
        )
    
    # Track changes
    changes = {}
    
    # Update fields
    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        if hasattr(incident, field):
            old_value = getattr(incident, field)
            if old_value != value:
                changes[field] = {"old": str(old_value), "new": str(value)}
            setattr(incident, field, value)
    
    incident.updated_by = current_user.id
    incident.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(incident)
    
    # Audit log
    if changes:
        AuditService.log_entity_update(
            db=db,
            org_id=current_user.org_id,
            user_id=current_user.id,
            email=current_user.email,
            entity_type="incident",
            entity_id=incident.id,
            changes=changes,
        )
    
    return IncidentResponse(
        id=incident.id,
        org_id=incident.org_id,
        title=incident.title,
        description=incident.description,
        severity=incident.severity,
        status=incident.status,
        service=incident.service,
        started_at=incident.started_at,
        resolved_at=incident.resolved_at,
        timeline_notes=incident.timeline_notes,
        created_by=incident.created_by,
        updated_by=incident.updated_by,
        created_at=incident.created_at,
        updated_at=incident.updated_at,
        mttr_minutes=incident.mttr_minutes,
    )


@router.delete("/{incident_id}", response_model=MessageResponse)
async def delete_incident(
    incident_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """
    Delete an incident.
    """
    RBACService.check_permission(current_user.role, "incidents:delete")
    
    incident = db.query(Incident).filter(
        Incident.id == incident_id,
        Incident.org_id == current_user.org_id,
    ).first()
    
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found",
        )
    
    # Audit log before delete
    AuditService.log_entity_delete(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="incident",
        entity_id=incident.id,
    )
    
    db.delete(incident)
    db.commit()
    
    return MessageResponse(message="Incident deleted successfully")


@router.post("/{incident_id}/resolve", response_model=IncidentResponse)
async def resolve_incident(
    incident_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> IncidentResponse:
    """
    Mark an incident as resolved.
    """
    RBACService.check_permission(current_user.role, "incidents:update")
    
    incident = db.query(Incident).filter(
        Incident.id == incident_id,
        Incident.org_id == current_user.org_id,
    ).first()
    
    if not incident:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found",
        )
    
    incident.status = IncidentStatus.RESOLVED
    incident.resolved_at = datetime.utcnow()
    incident.updated_by = current_user.id
    incident.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(incident)
    
    # Audit log
    AuditService.log(
        db=db,
        org_id=current_user.org_id,
        action=AuditService.log.__self__.__class__.__dict__,  # Simplified
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        entity_type="incident",
        entity_id=incident.id,
        metadata={"action": "resolved", "mttr_minutes": incident.mttr_minutes},
    )
    
    return IncidentResponse(
        id=incident.id,
        org_id=incident.org_id,
        title=incident.title,
        description=incident.description,
        severity=incident.severity,
        status=incident.status,
        service=incident.service,
        started_at=incident.started_at,
        resolved_at=incident.resolved_at,
        timeline_notes=incident.timeline_notes,
        created_by=incident.created_by,
        updated_by=incident.updated_by,
        created_at=incident.created_at,
        updated_at=incident.updated_at,
        mttr_minutes=incident.mttr_minutes,
    )
