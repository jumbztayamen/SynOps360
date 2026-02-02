"""
SynOPS360 API - Dashboard Schemas
"""
from datetime import datetime
from typing import List, Literal

from pydantic import BaseModel


class AvailabilityMetric(BaseModel):
    """Availability metric."""
    
    service: str
    availability_percent: float
    uptime_minutes: int
    downtime_minutes: int


class IncidentMetric(BaseModel):
    """Incident metrics."""
    
    open_count: int
    resolved_count: int
    total_count: int
    by_severity: dict[str, int]
    mttr_minutes: float | None  # Average MTTR


class ChangeMetric(BaseModel):
    """Change metrics."""
    
    pending_approval: int
    approved: int
    in_progress: int
    completed: int
    failed: int
    total: int


class DRStatusMetric(BaseModel):
    """DR test status metric."""
    
    last_test_date: datetime | None
    last_test_result: str | None
    tests_in_period: int
    pass_rate: float
    days_since_last_test: int | None
    overdue: bool


class SystemHealthStatus(BaseModel):
    """System health status."""
    
    overall_status: Literal["healthy", "degraded", "critical"]
    api_status: Literal["up", "down"]
    db_status: Literal["up", "down"]
    components: List[dict]
    last_check: datetime


class RiskBanner(BaseModel):
    """Risk banner for dashboard alerts."""
    
    show: bool
    message: str | None = None
    severity: Literal["info", "warning", "critical"] = "info"
    details: str | None = None


class DashboardMetrics(BaseModel):
    """Complete dashboard metrics."""
    
    period: str  # "24h", "7d", "30d"
    availability: List[AvailabilityMetric]
    overall_availability: float
    incidents: IncidentMetric
    changes: ChangeMetric
    dr_status: DRStatusMetric
    risk_banner: RiskBanner | None = None
    last_updated: datetime
