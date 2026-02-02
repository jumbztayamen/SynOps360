"""
SynOPS360 API - RBAC Service
"""
from functools import wraps
from typing import Callable, List, Set
from uuid import UUID

from fastapi import HTTPException, status

from syn360_api.models.user import UserRole


# Permission definitions
PERMISSIONS = {
    # Dashboard
    "dashboard:view": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER, UserRole.COMPLIANCE_LEAD, UserRole.VIEWER},
    
    # Incidents
    "incidents:view": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER, UserRole.COMPLIANCE_LEAD, UserRole.VIEWER},
    "incidents:create": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER},
    "incidents:update": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER},
    "incidents:delete": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER},
    
    # Changes
    "changes:view": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER, UserRole.COMPLIANCE_LEAD, UserRole.VIEWER},
    "changes:create": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER},
    "changes:update": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER},
    "changes:delete": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER},
    "changes:approve": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER},
    
    # Controls
    "controls:view": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER, UserRole.COMPLIANCE_LEAD, UserRole.VIEWER},
    "controls:create": {UserRole.SUPERADMIN, UserRole.COMPLIANCE_LEAD},
    "controls:update": {UserRole.SUPERADMIN, UserRole.COMPLIANCE_LEAD},
    "controls:delete": {UserRole.SUPERADMIN, UserRole.COMPLIANCE_LEAD},
    "controls:review": {UserRole.SUPERADMIN, UserRole.COMPLIANCE_LEAD},
    
    # Evidence
    "evidence:view": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER, UserRole.COMPLIANCE_LEAD, UserRole.VIEWER},
    "evidence:create": {UserRole.SUPERADMIN, UserRole.COMPLIANCE_LEAD},
    "evidence:update": {UserRole.SUPERADMIN, UserRole.COMPLIANCE_LEAD},
    "evidence:delete": {UserRole.SUPERADMIN, UserRole.COMPLIANCE_LEAD},
    
    # DR Tests
    "dr_tests:view": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER, UserRole.COMPLIANCE_LEAD, UserRole.VIEWER},
    "dr_tests:create": {UserRole.SUPERADMIN, UserRole.COMPLIANCE_LEAD},
    "dr_tests:update": {UserRole.SUPERADMIN, UserRole.COMPLIANCE_LEAD},
    "dr_tests:delete": {UserRole.SUPERADMIN, UserRole.COMPLIANCE_LEAD},
    
    # Audit
    "audit:view": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER, UserRole.COMPLIANCE_LEAD},
    
    # Directory
    "directory:view": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER, UserRole.COMPLIANCE_LEAD, UserRole.VIEWER},
    
    # Users
    "users:view": {UserRole.SUPERADMIN, UserRole.OPS_MANAGER, UserRole.COMPLIANCE_LEAD, UserRole.VIEWER},
    "users:create": {UserRole.SUPERADMIN},
    "users:update": {UserRole.SUPERADMIN},
    "users:delete": {UserRole.SUPERADMIN},
}


class RBACService:
    """Role-based access control service."""
    
    @staticmethod
    def get_role_permissions(role: UserRole) -> Set[str]:
        """Get all permissions for a role."""
        permissions = set()
        for permission, roles in PERMISSIONS.items():
            if role in roles:
                permissions.add(permission)
        return permissions
    
    @staticmethod
    def has_permission(role: UserRole, permission: str) -> bool:
        """Check if a role has a specific permission."""
        allowed_roles = PERMISSIONS.get(permission, set())
        return role in allowed_roles
    
    @staticmethod
    def check_permission(role: UserRole, permission: str) -> None:
        """Check permission and raise exception if not allowed."""
        if not RBACService.has_permission(role, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission}",
            )
    
    @staticmethod
    def has_any_role(user_role: UserRole, allowed_roles: List[UserRole]) -> bool:
        """Check if user has any of the allowed roles."""
        return user_role in allowed_roles
    
    @staticmethod
    def check_role(user_role: UserRole, allowed_roles: List[UserRole]) -> None:
        """Check if user has required role, raise exception if not."""
        if not RBACService.has_any_role(user_role, allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient role permissions",
            )


def require_roles(*roles: UserRole) -> Callable:
    """Decorator to require specific roles for endpoint access."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get current user from kwargs
            current_user = kwargs.get("current_user")
            if not current_user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required",
                )
            
            if current_user.role not in roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Insufficient permissions",
                )
            
            return await func(*args, **kwargs)
        return wrapper
    return decorator
