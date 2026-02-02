"""
SynOPS360 API - Dashboard Router
"""
from datetime import datetime, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, and_
from sqlalchemy.orm import Session

from syn360_api.db import get_db
from syn360_api.models.incident import Incident, IncidentStatus, IncidentSeverity
from syn360_api.models.change import Change, ChangeStatus, CABStatus
from syn360_api.models.dr_test import DRTest, DRTestResult
from syn360_api.schemas.dashboard import (
    DashboardMetrics,
    AvailabilityMetric,
    IncidentMetric,
    ChangeMetric,
    DRStatusMetric,
    RiskBanner,
    SystemHealthStatus,
)
from syn360_api.routers.deps import get_current_user, CurrentUser

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def get_period_start(period: str) -> datetime:
    """Get start datetime for period filter."""
    now = datetime.utcnow()
    if period == "24h":
        return now - timedelta(hours=24)
    elif period == "7d":
        return now - timedelta(days=7)
    elif period == "30d":
        return now - timedelta(days=30)
    return now - timedelta(days=7)  # Default to 7d


@router.get("/metrics", response_model=DashboardMetrics)
async def get_dashboard_metrics(
    period: Literal["24h", "7d", "30d"] = Query(default="7d"),
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardMetrics:
    """
    Get dashboard metrics for the specified period.
    """
    period_start = get_period_start(period)
    org_id = current_user.org_id
    
    # Get incidents for period
    incidents = db.query(Incident).filter(
        Incident.org_id == org_id,
        Incident.started_at >= period_start,
    ).all()
    
    open_incidents = [i for i in incidents if i.status not in [IncidentStatus.RESOLVED, IncidentStatus.CLOSED]]
    resolved_incidents = [i for i in incidents if i.status in [IncidentStatus.RESOLVED, IncidentStatus.CLOSED]]
    
    # Calculate MTTR
    mttr_values = [i.mttr_minutes for i in resolved_incidents if i.mttr_minutes is not None]
    avg_mttr = sum(mttr_values) / len(mttr_values) if mttr_values else None
    
    # Count by severity
    severity_counts = {}
    for sev in IncidentSeverity:
        severity_counts[sev.value] = len([i for i in incidents if i.severity == sev])
    
    incident_metric = IncidentMetric(
        open_count=len(open_incidents),
        resolved_count=len(resolved_incidents),
        total_count=len(incidents),
        by_severity=severity_counts,
        mttr_minutes=avg_mttr,
    )
    
    # Get changes for period
    changes = db.query(Change).filter(
        Change.org_id == org_id,
        Change.created_at >= period_start,
    ).all()
    
    change_metric = ChangeMetric(
        pending_approval=len([c for c in changes if c.cab_status == CABStatus.PENDING]),
        approved=len([c for c in changes if c.cab_status == CABStatus.APPROVED]),
        in_progress=len([c for c in changes if c.status == ChangeStatus.IN_PROGRESS]),
        completed=len([c for c in changes if c.status == ChangeStatus.COMPLETED]),
        failed=len([c for c in changes if c.status in [ChangeStatus.FAILED, ChangeStatus.ROLLED_BACK]]),
        total=len(changes),
    )
    
    # Get DR test status
    dr_tests = db.query(DRTest).filter(
        DRTest.org_id == org_id,
    ).order_by(DRTest.test_date.desc()).all()
    
    last_test = dr_tests[0] if dr_tests else None
    tests_in_period = [t for t in dr_tests if t.test_date >= period_start]
    passed_tests = [t for t in tests_in_period if t.result == DRTestResult.PASS]
    
    days_since_last = None
    if last_test:
        days_since_last = (datetime.utcnow() - last_test.test_date).days
    
    dr_metric = DRStatusMetric(
        last_test_date=last_test.test_date if last_test else None,
        last_test_result=last_test.result.value if last_test else None,
        tests_in_period=len(tests_in_period),
        pass_rate=len(passed_tests) / len(tests_in_period) * 100 if tests_in_period else 0,
        days_since_last_test=days_since_last,
        overdue=days_since_last is not None and days_since_last > 90,
    )
    
    # Calculate availability (simplified - based on incident downtime)
    total_minutes = int((datetime.utcnow() - period_start).total_seconds() / 60)
    downtime_minutes = sum(i.mttr_minutes or 0 for i in resolved_incidents)
    uptime_minutes = total_minutes - downtime_minutes
    overall_availability = (uptime_minutes / total_minutes * 100) if total_minutes > 0 else 100
    
    # Service-level availability (simplified)
    services = list(set(i.service for i in incidents))
    availability_metrics = []
    for service in services[:5]:  # Top 5 services
        service_incidents = [i for i in resolved_incidents if i.service == service]
        service_downtime = sum(i.mttr_minutes or 0 for i in service_incidents)
        service_uptime = total_minutes - service_downtime
        availability_metrics.append(AvailabilityMetric(
            service=service,
            availability_percent=round((service_uptime / total_minutes * 100) if total_minutes > 0 else 100, 2),
            uptime_minutes=service_uptime,
            downtime_minutes=service_downtime,
        ))
    
    # Risk banner - show if DR test failed recently
    risk_banner = None
    if last_test and last_test.result == DRTestResult.FAIL:
        ninety_days_ago = datetime.utcnow() - timedelta(days=90)
        if last_test.test_date >= ninety_days_ago:
            risk_banner = RiskBanner(
                show=True,
                message="DR Test Failed",
                severity="critical",
                details=f"Last DR test on {last_test.test_date.strftime('%Y-%m-%d')} failed. Review findings and action items.",
            )
    elif dr_metric.overdue:
        risk_banner = RiskBanner(
            show=True,
            message="DR Test Overdue",
            severity="warning",
            details=f"No DR test conducted in {days_since_last} days. Schedule a test soon.",
        )
    
    return DashboardMetrics(
        period=period,
        availability=availability_metrics,
        overall_availability=round(overall_availability, 2),
        incidents=incident_metric,
        changes=change_metric,
        dr_status=dr_metric,
        risk_banner=risk_banner,
        last_updated=datetime.utcnow(),
    )


@router.get("/health", response_model=SystemHealthStatus)
async def get_system_health(
    current_user: CurrentUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SystemHealthStatus:
    """
    Get system health status.
    """
    # Check database
    db_status = "up"
    try:
        db.execute("SELECT 1")
    except Exception:
        db_status = "down"
    
    # Components status
    components = [
        {"name": "API Server", "status": "up", "latency_ms": 5},
        {"name": "Database", "status": db_status, "latency_ms": 10 if db_status == "up" else None},
        {"name": "Authentication", "status": "up", "latency_ms": 2},
        {"name": "Audit Logging", "status": "up", "latency_ms": 3},
    ]
    
    # Determine overall status
    down_count = sum(1 for c in components if c["status"] == "down")
    if down_count == 0:
        overall = "healthy"
    elif down_count < len(components) / 2:
        overall = "degraded"
    else:
        overall = "critical"
    
    return SystemHealthStatus(
        overall_status=overall,
        api_status="up",
        db_status=db_status,
        components=components,
        last_check=datetime.utcnow(),
    )
