"""
SynOPS360 API - Routers Package
"""
from syn360_api.routers.auth import router as auth_router
from syn360_api.routers.dashboard import router as dashboard_router
from syn360_api.routers.ops_incidents import router as incidents_router
from syn360_api.routers.ops_changes import router as changes_router
from syn360_api.routers.governance import router as governance_router
from syn360_api.routers.directory import router as directory_router
from syn360_api.routers.audit import router as audit_router

__all__ = [
    "auth_router",
    "dashboard_router",
    "incidents_router",
    "changes_router",
    "governance_router",
    "directory_router",
    "audit_router",
]
