"""
SynOPS360 API - Governance Router (Controls, Evidence, DR Tests)
"""
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from syn360_api.db import get_db
from syn360_api.models.control import Control, ControlStatus
from syn360_api.models.evidence import Evidence
from syn360_api.models.dr_test import DRTest, DRTestResult
from syn360_api.schemas.control import (
    ControlCreate,
    ControlUpdate,
    ControlResponse,
    ControlReviewRequest,
)
from syn360_api.schemas.evidence import (
    EvidenceCreate,
    EvidenceUpdate,
    EvidenceResponse,
)
from syn360_api.schemas.dr_test import (
    DRTestCreate,
    DRTestUpdate,
    DRTestResponse,
    ActionItem,
)
from syn360_api.schemas.common import PaginatedResponse, MessageResponse
from syn360_api.services.rbac_service import RBACService
from syn360_api.services.audit_service import AuditService
from syn360_api.routers.deps import get_current_user, CurrentUser

router = APIRouter(prefix="/governance", tags=["Governance"])


# ============== CONTROLS ==============

@router.get("/controls", response_model=PaginatedResponse[ControlResponse])
async def list_controls(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status_filter: Optional[ControlStatus] = Query(default=None, alias="status"),
    category: Optional[str] = None,
    framework: Optional[str] = None,
    search: Optional[str] = None,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[ControlResponse]:
    """List controls with pagination and filters."""
    RBACService.check_permission(current_user.role, "controls:view")
    
    query = db.query(Control).filter(Control.org_id == current_user.org_id)
    
    if status_filter:
        query = query.filter(Control.status == status_filter)
    if category:
        query = query.filter(Control.category.ilike(f"%{category}%"))
    if framework:
        query = query.filter(Control.framework.ilike(f"%{framework}%"))
    if search:
        query = query.filter(
            (Control.name.ilike(f"%{search}%")) |
            (Control.control_id.ilike(f"%{search}%"))
        )
    
    total = query.count()
    controls = query.order_by(Control.control_id).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = [
        ControlResponse(
            id=c.id,
            org_id=c.org_id,
            control_id=c.control_id,
            name=c.name,
            description=c.description,
            category=c.category,
            framework=c.framework,
            owner_id=c.owner_id,
            owner_name=c.owner_name,
            status=c.status,
            last_reviewed_at=c.last_reviewed_at,
            last_reviewed_by=c.last_reviewed_by,
            next_review_date=c.next_review_date,
            review_notes=c.review_notes,
            created_by=c.created_by,
            created_at=c.created_at,
            updated_at=c.updated_at,
        )
        for c in controls
    ]
    
    return PaginatedResponse.create(items=items, total=total, page=page, page_size=page_size)


@router.post("/controls", response_model=ControlResponse, status_code=status.HTTP_201_CREATED)
async def create_control(
    control_data: ControlCreate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ControlResponse:
    """Create a new control."""
    RBACService.check_permission(current_user.role, "controls:create")
    
    control = Control(
        org_id=current_user.org_id,
        control_id=control_data.control_id,
        name=control_data.name,
        description=control_data.description,
        category=control_data.category,
        framework=control_data.framework,
        owner_id=control_data.owner_id,
        owner_name=control_data.owner_name,
        status=control_data.status,
        next_review_date=control_data.next_review_date,
        created_by=current_user.id,
    )
    
    db.add(control)
    db.commit()
    db.refresh(control)
    
    AuditService.log_entity_create(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="control",
        entity_id=control.id,
    )
    
    return ControlResponse(
        id=control.id,
        org_id=control.org_id,
        control_id=control.control_id,
        name=control.name,
        description=control.description,
        category=control.category,
        framework=control.framework,
        owner_id=control.owner_id,
        owner_name=control.owner_name,
        status=control.status,
        last_reviewed_at=control.last_reviewed_at,
        last_reviewed_by=control.last_reviewed_by,
        next_review_date=control.next_review_date,
        review_notes=control.review_notes,
        created_by=control.created_by,
        created_at=control.created_at,
        updated_at=control.updated_at,
    )


@router.get("/controls/{control_id}", response_model=ControlResponse)
async def get_control(
    control_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ControlResponse:
    """Get a specific control."""
    RBACService.check_permission(current_user.role, "controls:view")
    
    control = db.query(Control).filter(
        Control.id == control_id,
        Control.org_id == current_user.org_id,
    ).first()
    
    if not control:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Control not found")
    
    return ControlResponse(
        id=control.id,
        org_id=control.org_id,
        control_id=control.control_id,
        name=control.name,
        description=control.description,
        category=control.category,
        framework=control.framework,
        owner_id=control.owner_id,
        owner_name=control.owner_name,
        status=control.status,
        last_reviewed_at=control.last_reviewed_at,
        last_reviewed_by=control.last_reviewed_by,
        next_review_date=control.next_review_date,
        review_notes=control.review_notes,
        created_by=control.created_by,
        created_at=control.created_at,
        updated_at=control.updated_at,
    )


@router.patch("/controls/{control_id}", response_model=ControlResponse)
async def update_control(
    control_id: UUID,
    update_data: ControlUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ControlResponse:
    """Update a control."""
    RBACService.check_permission(current_user.role, "controls:update")
    
    control = db.query(Control).filter(
        Control.id == control_id,
        Control.org_id == current_user.org_id,
    ).first()
    
    if not control:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Control not found")
    
    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        if hasattr(control, field):
            setattr(control, field, value)
    
    control.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(control)
    
    AuditService.log_entity_update(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="control",
        entity_id=control.id,
    )
    
    return ControlResponse(
        id=control.id,
        org_id=control.org_id,
        control_id=control.control_id,
        name=control.name,
        description=control.description,
        category=control.category,
        framework=control.framework,
        owner_id=control.owner_id,
        owner_name=control.owner_name,
        status=control.status,
        last_reviewed_at=control.last_reviewed_at,
        last_reviewed_by=control.last_reviewed_by,
        next_review_date=control.next_review_date,
        review_notes=control.review_notes,
        created_by=control.created_by,
        created_at=control.created_at,
        updated_at=control.updated_at,
    )


@router.post("/controls/{control_id}/review", response_model=ControlResponse)
async def review_control(
    control_id: UUID,
    review_data: ControlReviewRequest,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ControlResponse:
    """Mark a control as reviewed."""
    RBACService.check_permission(current_user.role, "controls:review")
    
    control = db.query(Control).filter(
        Control.id == control_id,
        Control.org_id == current_user.org_id,
    ).first()
    
    if not control:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Control not found")
    
    control.status = review_data.status
    control.review_notes = review_data.notes
    control.last_reviewed_at = datetime.utcnow()
    control.last_reviewed_by = current_user.id
    control.next_review_date = review_data.next_review_date
    control.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(control)
    
    return ControlResponse(
        id=control.id,
        org_id=control.org_id,
        control_id=control.control_id,
        name=control.name,
        description=control.description,
        category=control.category,
        framework=control.framework,
        owner_id=control.owner_id,
        owner_name=control.owner_name,
        status=control.status,
        last_reviewed_at=control.last_reviewed_at,
        last_reviewed_by=control.last_reviewed_by,
        next_review_date=control.next_review_date,
        review_notes=control.review_notes,
        created_by=control.created_by,
        created_at=control.created_at,
        updated_at=control.updated_at,
    )


@router.delete("/controls/{control_id}", response_model=MessageResponse)
async def delete_control(
    control_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """Delete a control."""
    RBACService.check_permission(current_user.role, "controls:delete")
    
    control = db.query(Control).filter(
        Control.id == control_id,
        Control.org_id == current_user.org_id,
    ).first()
    
    if not control:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Control not found")
    
    AuditService.log_entity_delete(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="control",
        entity_id=control.id,
    )
    
    db.delete(control)
    db.commit()
    
    return MessageResponse(message="Control deleted successfully")


# ============== EVIDENCE ==============

@router.get("/evidence", response_model=PaginatedResponse[EvidenceResponse])
async def list_evidence(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    category: Optional[str] = None,
    control_id: Optional[UUID] = None,
    search: Optional[str] = None,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[EvidenceResponse]:
    """List evidence records."""
    RBACService.check_permission(current_user.role, "evidence:view")
    
    query = db.query(Evidence).filter(Evidence.org_id == current_user.org_id)
    
    if category:
        query = query.filter(Evidence.category.ilike(f"%{category}%"))
    if control_id:
        query = query.filter(Evidence.control_id == control_id)
    if search:
        query = query.filter(Evidence.title.ilike(f"%{search}%"))
    
    total = query.count()
    evidence_list = query.order_by(Evidence.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = [
        EvidenceResponse(
            id=e.id,
            org_id=e.org_id,
            title=e.title,
            description=e.description,
            control_id=e.control_id,
            file_name=e.file_name,
            file_type=e.file_type,
            file_size=e.file_size,
            file_hash=e.file_hash,
            storage_reference=e.storage_reference,
            category=e.category,
            tags=e.tags or [],
            valid_from=e.valid_from,
            valid_until=e.valid_until,
            is_valid=e.is_valid,
            uploaded_by=e.uploaded_by,
            created_at=e.created_at,
            updated_at=e.updated_at,
        )
        for e in evidence_list
    ]
    
    return PaginatedResponse.create(items=items, total=total, page=page, page_size=page_size)


@router.post("/evidence", response_model=EvidenceResponse, status_code=status.HTTP_201_CREATED)
async def create_evidence(
    evidence_data: EvidenceCreate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EvidenceResponse:
    """Create a new evidence record."""
    RBACService.check_permission(current_user.role, "evidence:create")
    
    evidence = Evidence(
        org_id=current_user.org_id,
        title=evidence_data.title,
        description=evidence_data.description,
        control_id=evidence_data.control_id,
        file_name=evidence_data.file_name,
        file_type=evidence_data.file_type,
        file_size=evidence_data.file_size,
        file_hash=evidence_data.file_hash,
        category=evidence_data.category,
        tags=evidence_data.tags,
        valid_from=evidence_data.valid_from,
        valid_until=evidence_data.valid_until,
        uploaded_by=current_user.id,
    )
    
    db.add(evidence)
    db.commit()
    db.refresh(evidence)
    
    AuditService.log_entity_create(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="evidence",
        entity_id=evidence.id,
    )
    
    return EvidenceResponse(
        id=evidence.id,
        org_id=evidence.org_id,
        title=evidence.title,
        description=evidence.description,
        control_id=evidence.control_id,
        file_name=evidence.file_name,
        file_type=evidence.file_type,
        file_size=evidence.file_size,
        file_hash=evidence.file_hash,
        storage_reference=evidence.storage_reference,
        category=evidence.category,
        tags=evidence.tags or [],
        valid_from=evidence.valid_from,
        valid_until=evidence.valid_until,
        is_valid=evidence.is_valid,
        uploaded_by=evidence.uploaded_by,
        created_at=evidence.created_at,
        updated_at=evidence.updated_at,
    )


@router.delete("/evidence/{evidence_id}", response_model=MessageResponse)
async def delete_evidence(
    evidence_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """Delete evidence record."""
    RBACService.check_permission(current_user.role, "evidence:delete")
    
    evidence = db.query(Evidence).filter(
        Evidence.id == evidence_id,
        Evidence.org_id == current_user.org_id,
    ).first()
    
    if not evidence:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evidence not found")
    
    AuditService.log_entity_delete(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="evidence",
        entity_id=evidence.id,
    )
    
    db.delete(evidence)
    db.commit()
    
    return MessageResponse(message="Evidence deleted successfully")


# ============== DR TESTS ==============

@router.get("/dr-tests", response_model=PaginatedResponse[DRTestResponse])
async def list_dr_tests(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    result_filter: Optional[DRTestResult] = Query(default=None, alias="result"),
    test_type: Optional[str] = None,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PaginatedResponse[DRTestResponse]:
    """List DR tests."""
    RBACService.check_permission(current_user.role, "dr_tests:view")
    
    query = db.query(DRTest).filter(DRTest.org_id == current_user.org_id)
    
    if result_filter:
        query = query.filter(DRTest.result == result_filter)
    if test_type:
        query = query.filter(DRTest.test_type.ilike(f"%{test_type}%"))
    
    total = query.count()
    dr_tests = query.order_by(DRTest.test_date.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    items = [
        DRTestResponse(
            id=t.id,
            org_id=t.org_id,
            title=t.title,
            test_date=t.test_date,
            scope=t.scope,
            test_type=t.test_type,
            rto_target=t.rto_target,
            rpo_target=t.rpo_target,
            rto_achieved=t.rto_achieved,
            rpo_achieved=t.rpo_achieved,
            rto_met=t.rto_met,
            rpo_met=t.rpo_met,
            result=t.result,
            findings=t.findings,
            action_items=[ActionItem(**ai) for ai in (t.action_items or [])],
            participants=t.participants or [],
            conducted_by=t.conducted_by,
            created_at=t.created_at,
            updated_at=t.updated_at,
        )
        for t in dr_tests
    ]
    
    return PaginatedResponse.create(items=items, total=total, page=page, page_size=page_size)


@router.post("/dr-tests", response_model=DRTestResponse, status_code=status.HTTP_201_CREATED)
async def create_dr_test(
    test_data: DRTestCreate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DRTestResponse:
    """Create a new DR test record."""
    RBACService.check_permission(current_user.role, "dr_tests:create")
    
    dr_test = DRTest(
        org_id=current_user.org_id,
        title=test_data.title,
        test_date=test_data.test_date,
        scope=test_data.scope,
        test_type=test_data.test_type,
        rto_target=test_data.rto_target,
        rpo_target=test_data.rpo_target,
        rto_achieved=test_data.rto_achieved,
        rpo_achieved=test_data.rpo_achieved,
        result=test_data.result,
        findings=test_data.findings,
        action_items=[ai.model_dump() for ai in (test_data.action_items or [])],
        participants=test_data.participants,
        conducted_by=current_user.id,
    )
    
    db.add(dr_test)
    db.commit()
    db.refresh(dr_test)
    
    AuditService.log_entity_create(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="dr_test",
        entity_id=dr_test.id,
    )
    
    return DRTestResponse(
        id=dr_test.id,
        org_id=dr_test.org_id,
        title=dr_test.title,
        test_date=dr_test.test_date,
        scope=dr_test.scope,
        test_type=dr_test.test_type,
        rto_target=dr_test.rto_target,
        rpo_target=dr_test.rpo_target,
        rto_achieved=dr_test.rto_achieved,
        rpo_achieved=dr_test.rpo_achieved,
        rto_met=dr_test.rto_met,
        rpo_met=dr_test.rpo_met,
        result=dr_test.result,
        findings=dr_test.findings,
        action_items=[ActionItem(**ai) for ai in (dr_test.action_items or [])],
        participants=dr_test.participants or [],
        conducted_by=dr_test.conducted_by,
        created_at=dr_test.created_at,
        updated_at=dr_test.updated_at,
    )


@router.get("/dr-tests/{test_id}", response_model=DRTestResponse)
async def get_dr_test(
    test_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DRTestResponse:
    """Get a specific DR test."""
    RBACService.check_permission(current_user.role, "dr_tests:view")
    
    dr_test = db.query(DRTest).filter(
        DRTest.id == test_id,
        DRTest.org_id == current_user.org_id,
    ).first()
    
    if not dr_test:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="DR test not found")
    
    return DRTestResponse(
        id=dr_test.id,
        org_id=dr_test.org_id,
        title=dr_test.title,
        test_date=dr_test.test_date,
        scope=dr_test.scope,
        test_type=dr_test.test_type,
        rto_target=dr_test.rto_target,
        rpo_target=dr_test.rpo_target,
        rto_achieved=dr_test.rto_achieved,
        rpo_achieved=dr_test.rpo_achieved,
        rto_met=dr_test.rto_met,
        rpo_met=dr_test.rpo_met,
        result=dr_test.result,
        findings=dr_test.findings,
        action_items=[ActionItem(**ai) for ai in (dr_test.action_items or [])],
        participants=dr_test.participants or [],
        conducted_by=dr_test.conducted_by,
        created_at=dr_test.created_at,
        updated_at=dr_test.updated_at,
    )


@router.patch("/dr-tests/{test_id}", response_model=DRTestResponse)
async def update_dr_test(
    test_id: UUID,
    update_data: DRTestUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DRTestResponse:
    """Update a DR test."""
    RBACService.check_permission(current_user.role, "dr_tests:update")
    
    dr_test = db.query(DRTest).filter(
        DRTest.id == test_id,
        DRTest.org_id == current_user.org_id,
    ).first()
    
    if not dr_test:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="DR test not found")
    
    update_dict = update_data.model_dump(exclude_unset=True)
    if "action_items" in update_dict and update_dict["action_items"]:
        update_dict["action_items"] = [ai.model_dump() for ai in update_dict["action_items"]]
    
    for field, value in update_dict.items():
        if hasattr(dr_test, field):
            setattr(dr_test, field, value)
    
    dr_test.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(dr_test)
    
    AuditService.log_entity_update(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="dr_test",
        entity_id=dr_test.id,
    )
    
    return DRTestResponse(
        id=dr_test.id,
        org_id=dr_test.org_id,
        title=dr_test.title,
        test_date=dr_test.test_date,
        scope=dr_test.scope,
        test_type=dr_test.test_type,
        rto_target=dr_test.rto_target,
        rpo_target=dr_test.rpo_target,
        rto_achieved=dr_test.rto_achieved,
        rpo_achieved=dr_test.rpo_achieved,
        rto_met=dr_test.rto_met,
        rpo_met=dr_test.rpo_met,
        result=dr_test.result,
        findings=dr_test.findings,
        action_items=[ActionItem(**ai) for ai in (dr_test.action_items or [])],
        participants=dr_test.participants or [],
        conducted_by=dr_test.conducted_by,
        created_at=dr_test.created_at,
        updated_at=dr_test.updated_at,
    )


@router.delete("/dr-tests/{test_id}", response_model=MessageResponse)
async def delete_dr_test(
    test_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """Delete a DR test."""
    RBACService.check_permission(current_user.role, "dr_tests:delete")
    
    dr_test = db.query(DRTest).filter(
        DRTest.id == test_id,
        DRTest.org_id == current_user.org_id,
    ).first()
    
    if not dr_test:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="DR test not found")
    
    AuditService.log_entity_delete(
        db=db,
        org_id=current_user.org_id,
        user_id=current_user.id,
        email=current_user.email,
        entity_type="dr_test",
        entity_id=dr_test.id,
    )
    
    db.delete(dr_test)
    db.commit()
    
    return MessageResponse(message="DR test deleted successfully")
