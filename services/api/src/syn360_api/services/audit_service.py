"""
SynOPS360 API - Audit Service
"""
from datetime import datetime
from typing import Any, Dict, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from syn360_api.models.audit_log import AuditLog, AuditAction


class AuditService:
    """Service for audit logging."""
    
    @staticmethod
    def log(
        db: Session,
        org_id: UUID,
        action: AuditAction,
        actor_user_id: Optional[UUID] = None,
        actor_email: Optional[str] = None,
        actor_ip: Optional[str] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[UUID] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AuditLog:
        """Create an audit log entry."""
        audit_log = AuditLog(
            org_id=org_id,
            actor_user_id=actor_user_id,
            actor_email=actor_email,
            actor_ip=actor_ip,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            metadata=metadata or {},
            timestamp=datetime.utcnow(),
        )
        db.add(audit_log)
        db.commit()
        db.refresh(audit_log)
        return audit_log
    
    @staticmethod
    def log_login_success(
        db: Session,
        org_id: UUID,
        user_id: UUID,
        email: str,
        ip_address: Optional[str] = None,
    ) -> AuditLog:
        """Log successful login."""
        return AuditService.log(
            db=db,
            org_id=org_id,
            action=AuditAction.LOGIN_SUCCESS,
            actor_user_id=user_id,
            actor_email=email,
            actor_ip=ip_address,
            metadata={"event": "User logged in successfully"},
        )
    
    @staticmethod
    def log_login_failed(
        db: Session,
        org_id: UUID,
        email: str,
        ip_address: Optional[str] = None,
        reason: str = "Invalid credentials",
    ) -> AuditLog:
        """Log failed login attempt."""
        return AuditService.log(
            db=db,
            org_id=org_id,
            action=AuditAction.LOGIN_FAILED,
            actor_email=email,
            actor_ip=ip_address,
            metadata={"reason": reason},
        )
    
    @staticmethod
    def log_entity_create(
        db: Session,
        org_id: UUID,
        user_id: UUID,
        email: str,
        entity_type: str,
        entity_id: UUID,
        entity_data: Optional[Dict[str, Any]] = None,
    ) -> AuditLog:
        """Log entity creation."""
        action_map = {
            "incident": AuditAction.INCIDENT_CREATE,
            "change": AuditAction.CHANGE_CREATE,
            "control": AuditAction.CONTROL_CREATE,
            "evidence": AuditAction.EVIDENCE_CREATE,
            "dr_test": AuditAction.DR_TEST_CREATE,
            "user": AuditAction.USER_CREATE,
        }
        action = action_map.get(entity_type.lower(), AuditAction.INCIDENT_CREATE)
        
        return AuditService.log(
            db=db,
            org_id=org_id,
            action=action,
            actor_user_id=user_id,
            actor_email=email,
            entity_type=entity_type,
            entity_id=entity_id,
            metadata={"created_data": entity_data} if entity_data else None,
        )
    
    @staticmethod
    def log_entity_update(
        db: Session,
        org_id: UUID,
        user_id: UUID,
        email: str,
        entity_type: str,
        entity_id: UUID,
        changes: Optional[Dict[str, Any]] = None,
    ) -> AuditLog:
        """Log entity update."""
        action_map = {
            "incident": AuditAction.INCIDENT_UPDATE,
            "change": AuditAction.CHANGE_UPDATE,
            "control": AuditAction.CONTROL_UPDATE,
            "evidence": AuditAction.EVIDENCE_UPDATE,
            "dr_test": AuditAction.DR_TEST_UPDATE,
            "user": AuditAction.USER_UPDATE,
        }
        action = action_map.get(entity_type.lower(), AuditAction.INCIDENT_UPDATE)
        
        return AuditService.log(
            db=db,
            org_id=org_id,
            action=action,
            actor_user_id=user_id,
            actor_email=email,
            entity_type=entity_type,
            entity_id=entity_id,
            metadata={"changes": changes} if changes else None,
        )
    
    @staticmethod
    def log_entity_delete(
        db: Session,
        org_id: UUID,
        user_id: UUID,
        email: str,
        entity_type: str,
        entity_id: UUID,
    ) -> AuditLog:
        """Log entity deletion."""
        action_map = {
            "incident": AuditAction.INCIDENT_DELETE,
            "change": AuditAction.CHANGE_DELETE,
            "control": AuditAction.CONTROL_DELETE,
            "evidence": AuditAction.EVIDENCE_DELETE,
            "dr_test": AuditAction.DR_TEST_DELETE,
            "user": AuditAction.USER_DELETE,
        }
        action = action_map.get(entity_type.lower(), AuditAction.INCIDENT_DELETE)
        
        return AuditService.log(
            db=db,
            org_id=org_id,
            action=action,
            actor_user_id=user_id,
            actor_email=email,
            entity_type=entity_type,
            entity_id=entity_id,
        )
    
    @staticmethod
    def log_change_approval(
        db: Session,
        org_id: UUID,
        user_id: UUID,
        email: str,
        change_id: UUID,
        approved: bool,
        notes: Optional[str] = None,
    ) -> AuditLog:
        """Log change approval/rejection."""
        action = AuditAction.CHANGE_APPROVE if approved else AuditAction.CHANGE_REJECT
        
        return AuditService.log(
            db=db,
            org_id=org_id,
            action=action,
            actor_user_id=user_id,
            actor_email=email,
            entity_type="change",
            entity_id=change_id,
            metadata={"approved": approved, "notes": notes},
        )
