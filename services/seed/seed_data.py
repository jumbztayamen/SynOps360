#!/usr/bin/env python3
"""
SynOPS360 - Database Seed Script

This script populates the database with demo data including:
- Demo organization
- Demo users with different roles
- Sample incidents, changes, controls, evidence, DR tests
- Sample audit logs
"""
import os
import uuid
from datetime import datetime, timedelta
from typing import List

from passlib.context import CryptContext
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from sqlalchemy import (
    Column, String, DateTime, Boolean, Text, Integer, BigInteger,
    ForeignKey, Enum as SQLEnum
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
import enum

# Password hashing
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# Database URL
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql://syn360user:syn360pass@localhost:5432/syn360"
)

# Create engine and session
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


# ============== ENUMS ==============

class UserRole(str, enum.Enum):
    SUPERADMIN = "SUPERADMIN"
    OPS_MANAGER = "OPS_MANAGER"
    COMPLIANCE_LEAD = "COMPLIANCE_LEAD"
    VIEWER = "VIEWER"


class IncidentSeverity(str, enum.Enum):
    SEV0 = "SEV0"
    SEV1 = "SEV1"
    SEV2 = "SEV2"
    SEV3 = "SEV3"
    SEV4 = "SEV4"


class IncidentStatus(str, enum.Enum):
    OPEN = "OPEN"
    INVESTIGATING = "INVESTIGATING"
    IDENTIFIED = "IDENTIFIED"
    MONITORING = "MONITORING"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


class ChangeStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    SCHEDULED = "SCHEDULED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"
    CANCELLED = "CANCELLED"


class CABStatus(str, enum.Enum):
    NOT_REQUIRED = "NOT_REQUIRED"
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    DEFERRED = "DEFERRED"


class ControlStatus(str, enum.Enum):
    COMPLIANT = "COMPLIANT"
    NON_COMPLIANT = "NON_COMPLIANT"
    PARTIALLY_COMPLIANT = "PARTIALLY_COMPLIANT"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    UNDER_REVIEW = "UNDER_REVIEW"


class DRTestResult(str, enum.Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    PARTIAL = "PARTIAL"
    CANCELLED = "CANCELLED"


class AuditAction(str, enum.Enum):
    LOGIN_SUCCESS = "LOGIN_SUCCESS"
    LOGIN_FAILED = "LOGIN_FAILED"
    LOGOUT = "LOGOUT"
    TOKEN_REFRESH = "TOKEN_REFRESH"
    INCIDENT_CREATE = "INCIDENT_CREATE"
    INCIDENT_UPDATE = "INCIDENT_UPDATE"
    INCIDENT_DELETE = "INCIDENT_DELETE"
    INCIDENT_RESOLVE = "INCIDENT_RESOLVE"
    CHANGE_CREATE = "CHANGE_CREATE"
    CHANGE_UPDATE = "CHANGE_UPDATE"
    CHANGE_DELETE = "CHANGE_DELETE"
    CHANGE_APPROVE = "CHANGE_APPROVE"
    CHANGE_REJECT = "CHANGE_REJECT"
    CONTROL_CREATE = "CONTROL_CREATE"
    CONTROL_UPDATE = "CONTROL_UPDATE"
    CONTROL_DELETE = "CONTROL_DELETE"
    CONTROL_REVIEW = "CONTROL_REVIEW"
    EVIDENCE_CREATE = "EVIDENCE_CREATE"
    EVIDENCE_UPDATE = "EVIDENCE_UPDATE"
    EVIDENCE_DELETE = "EVIDENCE_DELETE"
    DR_TEST_CREATE = "DR_TEST_CREATE"
    DR_TEST_UPDATE = "DR_TEST_UPDATE"
    DR_TEST_DELETE = "DR_TEST_DELETE"
    USER_CREATE = "USER_CREATE"
    USER_UPDATE = "USER_UPDATE"
    USER_DELETE = "USER_DELETE"
    USER_ROLE_CHANGE = "USER_ROLE_CHANGE"


# ============== MODELS ==============

class Organization(Base):
    __tablename__ = "organizations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.VIEWER, nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    last_login = Column(DateTime, nullable=True)
    syn_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Incident(Base):
    __tablename__ = "incidents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(SQLEnum(IncidentSeverity), default=IncidentSeverity.SEV3, nullable=False)
    status = Column(SQLEnum(IncidentStatus), default=IncidentStatus.OPEN, nullable=False)
    service = Column(String(100), nullable=False)
    started_at = Column(DateTime, nullable=False)
    resolved_at = Column(DateTime, nullable=True)
    timeline_notes = Column(JSONB, default=list)
    created_by = Column(UUID(as_uuid=True), nullable=False)
    updated_by = Column(UUID(as_uuid=True), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Change(Base):
    __tablename__ = "changes"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    risk_score = Column(Integer, default=50)
    risk_justification = Column(Text, nullable=True)
    window_start = Column(DateTime, nullable=True)
    window_end = Column(DateTime, nullable=True)
    rollback_plan = Column(Text, nullable=True)
    affected_services = Column(String(500), nullable=True)
    status = Column(SQLEnum(ChangeStatus), default=ChangeStatus.DRAFT, nullable=False)
    cab_status = Column(SQLEnum(CABStatus), default=CABStatus.PENDING, nullable=False)
    cab_notes = Column(Text, nullable=True)
    cab_approved_by = Column(UUID(as_uuid=True), nullable=True)
    cab_approved_at = Column(DateTime, nullable=True)
    created_by = Column(UUID(as_uuid=True), nullable=False)
    updated_by = Column(UUID(as_uuid=True), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Control(Base):
    __tablename__ = "controls"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    control_id = Column(String(50), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=False)
    framework = Column(String(100), default="Internal")
    owner_id = Column(UUID(as_uuid=True), nullable=True)
    owner_name = Column(String(255), nullable=True)
    status = Column(SQLEnum(ControlStatus), default=ControlStatus.UNDER_REVIEW, nullable=False)
    last_reviewed_at = Column(DateTime, nullable=True)
    last_reviewed_by = Column(UUID(as_uuid=True), nullable=True)
    next_review_date = Column(DateTime, nullable=True)
    review_notes = Column(Text, nullable=True)
    created_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Evidence(Base):
    __tablename__ = "evidence"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    control_id = Column(UUID(as_uuid=True), ForeignKey("controls.id"), nullable=True)
    file_name = Column(String(255), nullable=True)
    file_type = Column(String(100), nullable=True)
    file_size = Column(BigInteger, nullable=True)
    file_hash = Column(String(128), nullable=True)
    storage_reference = Column(String(500), nullable=True)
    category = Column(String(100), default="General")
    tags = Column(JSONB, default=list)
    valid_from = Column(DateTime, nullable=True)
    valid_until = Column(DateTime, nullable=True)
    uploaded_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class DRTest(Base):
    __tablename__ = "dr_tests"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    title = Column(String(255), nullable=False)
    test_date = Column(DateTime, nullable=False)
    scope = Column(Text, nullable=False)
    test_type = Column(String(100), default="Tabletop")
    rto_target = Column(Integer, nullable=False)
    rpo_target = Column(Integer, nullable=False)
    rto_achieved = Column(Integer, nullable=True)
    rpo_achieved = Column(Integer, nullable=True)
    result = Column(SQLEnum(DRTestResult), default=DRTestResult.PASS, nullable=False)
    findings = Column(Text, nullable=True)
    action_items = Column(JSONB, default=list)
    participants = Column(JSONB, default=list)
    conducted_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    actor_user_id = Column(UUID(as_uuid=True), nullable=True)
    actor_email = Column(String(255), nullable=True)
    actor_ip = Column(String(45), nullable=True)
    action = Column(SQLEnum(AuditAction), nullable=False)
    entity_type = Column(String(50), nullable=True)
    entity_id = Column(UUID(as_uuid=True), nullable=True)
    metadata = Column(JSONB, default=dict)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)


# ============== SEED DATA ==============

def hash_password(password: str) -> str:
    """Hash a password using Argon2."""
    return pwd_context.hash(password)


def create_demo_org(db: Session) -> Organization:
    """Create demo organization."""
    org = Organization(
        id=uuid.UUID("00000000-0000-0000-0000-000000000001"),
        name="Syntegral Demo Org",
        slug="syntegral-demo",
        description="Demo organization for SynOPS360 platform demonstration",
        is_active=True,
    )
    db.add(org)
    db.flush()
    return org


def create_demo_users(db: Session, org_id: uuid.UUID) -> dict:
    """Create demo users."""
    password_hash = hash_password("Syn360!Demo1")
    
    users = {
        "superadmin": User(
            id=uuid.UUID("00000000-0000-0000-0000-000000000010"),
            org_id=org_id,
            email="superadmin@syntegral.demo",
            password_hash=password_hash,
            first_name="Super",
            last_name="Admin",
            role=UserRole.SUPERADMIN,
            is_active=True,
            is_verified=True,
            syn_id="SYN-001",
        ),
        "ops_manager": User(
            id=uuid.UUID("00000000-0000-0000-0000-000000000011"),
            org_id=org_id,
            email="ops.manager@syntegral.demo",
            password_hash=password_hash,
            first_name="Ops",
            last_name="Manager",
            role=UserRole.OPS_MANAGER,
            is_active=True,
            is_verified=True,
            syn_id="SYN-002",
        ),
        "compliance_lead": User(
            id=uuid.UUID("00000000-0000-0000-0000-000000000012"),
            org_id=org_id,
            email="compliance.lead@syntegral.demo",
            password_hash=password_hash,
            first_name="Compliance",
            last_name="Lead",
            role=UserRole.COMPLIANCE_LEAD,
            is_active=True,
            is_verified=True,
            syn_id="SYN-003",
        ),
        "viewer": User(
            id=uuid.UUID("00000000-0000-0000-0000-000000000013"),
            org_id=org_id,
            email="viewer@syntegral.demo",
            password_hash=password_hash,
            first_name="View",
            last_name="Only",
            role=UserRole.VIEWER,
            is_active=True,
            is_verified=True,
            syn_id="SYN-004",
        ),
    }
    
    for user in users.values():
        db.add(user)
    
    db.flush()
    return users


def create_sample_incidents(db: Session, org_id: uuid.UUID, user_id: uuid.UUID) -> List[Incident]:
    """Create sample incidents."""
    now = datetime.utcnow()
    
    incidents = [
        Incident(
            org_id=org_id,
            title="Database Connection Pool Exhaustion",
            description="Production database connection pool reached maximum capacity causing service degradation",
            severity=IncidentSeverity.SEV1,
            status=IncidentStatus.RESOLVED,
            service="Payment Gateway",
            started_at=now - timedelta(days=3, hours=14),
            resolved_at=now - timedelta(days=3, hours=12),
            timeline_notes=[
                {"timestamp": (now - timedelta(days=3, hours=14)).isoformat(), "author": "Ops Manager", "note": "Alert received from monitoring"},
                {"timestamp": (now - timedelta(days=3, hours=13)).isoformat(), "author": "Ops Manager", "note": "Identified connection leak in v2.3.1"},
                {"timestamp": (now - timedelta(days=3, hours=12)).isoformat(), "author": "Ops Manager", "note": "Deployed hotfix, connections normalized"},
            ],
            created_by=user_id,
        ),
        Incident(
            org_id=org_id,
            title="CDN Cache Invalidation Failure",
            description="Static assets not updating due to CDN cache invalidation service outage",
            severity=IncidentSeverity.SEV2,
            status=IncidentStatus.RESOLVED,
            service="Web Portal",
            started_at=now - timedelta(days=5, hours=8),
            resolved_at=now - timedelta(days=5, hours=6),
            created_by=user_id,
        ),
        Incident(
            org_id=org_id,
            title="API Latency Spike",
            description="Increased latency observed on user authentication endpoints",
            severity=IncidentSeverity.SEV3,
            status=IncidentStatus.MONITORING,
            service="Authentication Service",
            started_at=now - timedelta(hours=2),
            created_by=user_id,
        ),
        Incident(
            org_id=org_id,
            title="SSL Certificate Expiry Warning",
            description="SSL certificate for api.syntegral.io expires in 7 days",
            severity=IncidentSeverity.SEV4,
            status=IncidentStatus.OPEN,
            service="API Gateway",
            started_at=now - timedelta(hours=1),
            created_by=user_id,
        ),
        Incident(
            org_id=org_id,
            title="Memory Leak in Worker Service",
            description="Worker service memory usage increasing over time, requires restart every 12 hours",
            severity=IncidentSeverity.SEV2,
            status=IncidentStatus.INVESTIGATING,
            service="Background Workers",
            started_at=now - timedelta(days=1, hours=6),
            created_by=user_id,
        ),
    ]
    
    for incident in incidents:
        db.add(incident)
    
    db.flush()
    return incidents


def create_sample_changes(db: Session, org_id: uuid.UUID, user_id: uuid.UUID, approver_id: uuid.UUID) -> List[Change]:
    """Create sample changes."""
    now = datetime.utcnow()
    
    changes = [
        Change(
            org_id=org_id,
            title="Upgrade PostgreSQL to v16",
            description="Upgrade production database cluster from PostgreSQL 15 to 16 for performance improvements",
            risk_score=75,
            risk_justification="Major version upgrade with potential breaking changes",
            window_start=now + timedelta(days=7, hours=2),
            window_end=now + timedelta(days=7, hours=6),
            rollback_plan="1. Stop application traffic\n2. Restore from pre-upgrade snapshot\n3. Restart services on old cluster",
            affected_services="All services using primary database",
            status=ChangeStatus.PENDING_APPROVAL,
            cab_status=CABStatus.PENDING,
            created_by=user_id,
        ),
        Change(
            org_id=org_id,
            title="Deploy Feature Flag System",
            description="Implement LaunchDarkly integration for gradual feature rollouts",
            risk_score=35,
            window_start=now + timedelta(days=2),
            window_end=now + timedelta(days=2, hours=2),
            rollback_plan="Revert deployment, feature flags will be disabled",
            affected_services="Web Portal, Mobile API",
            status=ChangeStatus.APPROVED,
            cab_status=CABStatus.APPROVED,
            cab_approved_by=approver_id,
            cab_approved_at=now - timedelta(days=1),
            cab_notes="Approved - low risk change with good testing",
            created_by=user_id,
        ),
        Change(
            org_id=org_id,
            title="Update TLS Configuration",
            description="Disable TLS 1.0 and 1.1, enforce TLS 1.3 for improved security",
            risk_score=55,
            risk_justification="May impact legacy clients",
            window_start=now + timedelta(days=14),
            window_end=now + timedelta(days=14, hours=1),
            rollback_plan="Re-enable older TLS versions in load balancer configuration",
            affected_services="All public-facing services",
            status=ChangeStatus.DRAFT,
            cab_status=CABStatus.PENDING,
            created_by=user_id,
        ),
        Change(
            org_id=org_id,
            title="Kubernetes Node Pool Scaling",
            description="Increase worker node pool from 5 to 8 nodes to handle increased traffic",
            risk_score=25,
            window_start=now - timedelta(days=2),
            window_end=now - timedelta(days=2, hours=1),
            rollback_plan="Scale down node pool, pods will redistribute",
            affected_services="All containerized services",
            status=ChangeStatus.COMPLETED,
            cab_status=CABStatus.APPROVED,
            cab_approved_by=approver_id,
            cab_approved_at=now - timedelta(days=3),
            created_by=user_id,
        ),
    ]
    
    for change in changes:
        db.add(change)
    
    db.flush()
    return changes


def create_sample_controls(db: Session, org_id: uuid.UUID, user_id: uuid.UUID) -> List[Control]:
    """Create sample controls."""
    now = datetime.utcnow()
    
    controls = [
        Control(
            org_id=org_id,
            control_id="AC-1",
            name="Access Control Policy",
            description="The organization develops, documents, and disseminates access control policy and procedures",
            category="Access Control",
            framework="NIST 800-53",
            owner_name="Compliance Lead",
            status=ControlStatus.COMPLIANT,
            last_reviewed_at=now - timedelta(days=30),
            next_review_date=now + timedelta(days=60),
            review_notes="All access control policies reviewed and updated",
            created_by=user_id,
        ),
        Control(
            org_id=org_id,
            control_id="AC-2",
            name="Account Management",
            description="The organization manages information system accounts including identifying, selecting, authorizing, and monitoring",
            category="Access Control",
            framework="NIST 800-53",
            owner_name="IT Security",
            status=ControlStatus.COMPLIANT,
            last_reviewed_at=now - timedelta(days=15),
            next_review_date=now + timedelta(days=75),
            created_by=user_id,
        ),
        Control(
            org_id=org_id,
            control_id="SC-7",
            name="Boundary Protection",
            description="The information system monitors and controls communications at external and internal boundaries",
            category="System Protection",
            framework="NIST 800-53",
            owner_name="Network Team",
            status=ControlStatus.PARTIALLY_COMPLIANT,
            last_reviewed_at=now - timedelta(days=45),
            next_review_date=now + timedelta(days=15),
            review_notes="Internal segmentation needs improvement",
            created_by=user_id,
        ),
        Control(
            org_id=org_id,
            control_id="AU-2",
            name="Audit Events",
            description="The organization determines auditable events and maintains audit logs",
            category="Audit and Accountability",
            framework="NIST 800-53",
            owner_name="Security Operations",
            status=ControlStatus.COMPLIANT,
            last_reviewed_at=now - timedelta(days=20),
            next_review_date=now + timedelta(days=70),
            created_by=user_id,
        ),
        Control(
            org_id=org_id,
            control_id="CP-9",
            name="Information System Backup",
            description="The organization conducts backups of user-level and system-level information",
            category="Contingency Planning",
            framework="NIST 800-53",
            owner_name="Infrastructure Team",
            status=ControlStatus.COMPLIANT,
            last_reviewed_at=now - timedelta(days=10),
            next_review_date=now + timedelta(days=80),
            review_notes="Daily backups verified, tested quarterly",
            created_by=user_id,
        ),
        Control(
            org_id=org_id,
            control_id="IR-4",
            name="Incident Handling",
            description="The organization implements incident handling capability for security incidents",
            category="Incident Response",
            framework="NIST 800-53",
            owner_name="Security Operations",
            status=ControlStatus.UNDER_REVIEW,
            next_review_date=now + timedelta(days=5),
            created_by=user_id,
        ),
    ]
    
    for control in controls:
        db.add(control)
    
    db.flush()
    return controls


def create_sample_evidence(db: Session, org_id: uuid.UUID, user_id: uuid.UUID, controls: List[Control]) -> List[Evidence]:
    """Create sample evidence records."""
    now = datetime.utcnow()
    
    evidence_list = [
        Evidence(
            org_id=org_id,
            title="Access Control Policy Document",
            description="Current version of access control policy",
            control_id=controls[0].id,
            file_name="access_control_policy_v2.3.pdf",
            file_type="application/pdf",
            file_size=245678,
            file_hash="a1b2c3d4e5f6...",
            category="Policy Documents",
            tags=["policy", "access-control", "2024"],
            valid_from=now - timedelta(days=90),
            valid_until=now + timedelta(days=275),
            uploaded_by=user_id,
        ),
        Evidence(
            org_id=org_id,
            title="Quarterly Access Review Report",
            description="Q4 2025 user access review completion report",
            control_id=controls[1].id,
            file_name="q4_2025_access_review.xlsx",
            file_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            file_size=89234,
            category="Audit Reports",
            tags=["quarterly", "access-review", "2025"],
            valid_from=now - timedelta(days=30),
            uploaded_by=user_id,
        ),
        Evidence(
            org_id=org_id,
            title="Firewall Rule Audit",
            description="Annual firewall rule review and cleanup documentation",
            control_id=controls[2].id,
            file_name="firewall_audit_2025.pdf",
            file_type="application/pdf",
            file_size=156789,
            category="Technical Evidence",
            tags=["firewall", "network", "audit"],
            uploaded_by=user_id,
        ),
        Evidence(
            org_id=org_id,
            title="Backup Verification Report",
            description="Monthly backup verification test results",
            control_id=controls[4].id,
            file_name="backup_verification_jan2026.pdf",
            file_type="application/pdf",
            file_size=67890,
            category="Technical Evidence",
            tags=["backup", "verification", "monthly"],
            valid_from=now - timedelta(days=5),
            uploaded_by=user_id,
        ),
    ]
    
    for evidence in evidence_list:
        db.add(evidence)
    
    db.flush()
    return evidence_list


def create_sample_dr_tests(db: Session, org_id: uuid.UUID, user_id: uuid.UUID) -> List[DRTest]:
    """Create sample DR test records."""
    now = datetime.utcnow()
    
    dr_tests = [
        DRTest(
            org_id=org_id,
            title="Q4 2025 Full DR Test",
            test_date=now - timedelta(days=45),
            scope="Full application stack failover to DR region including database, compute, and CDN",
            test_type="Full",
            rto_target=60,  # 1 hour
            rpo_target=15,  # 15 minutes
            rto_achieved=52,
            rpo_achieved=12,
            result=DRTestResult.PASS,
            findings="All systems recovered within targets. Minor documentation gaps identified.",
            action_items=[
                {"item": "Update runbook with new load balancer configuration", "owner": "Network Team", "due_date": (now - timedelta(days=30)).isoformat(), "status": "COMPLETED"},
                {"item": "Add monitoring for DR region", "owner": "SRE Team", "due_date": (now - timedelta(days=15)).isoformat(), "status": "COMPLETED"},
            ],
            participants=["Ops Manager", "DBA Team", "Network Team", "Application Team"],
            conducted_by=user_id,
        ),
        DRTest(
            org_id=org_id,
            title="Database Failover Test",
            test_date=now - timedelta(days=15),
            scope="Database replication and failover to standby cluster",
            test_type="Simulation",
            rto_target=30,
            rpo_target=5,
            rto_achieved=28,
            rpo_achieved=3,
            result=DRTestResult.PASS,
            findings="Failover completed successfully. Connection string update process can be automated.",
            action_items=[
                {"item": "Implement automated DNS failover", "owner": "Infrastructure Team", "due_date": (now + timedelta(days=30)).isoformat(), "status": "OPEN"},
            ],
            participants=["DBA Team", "Application Team"],
            conducted_by=user_id,
        ),
        DRTest(
            org_id=org_id,
            title="Tabletop Exercise - Ransomware Scenario",
            test_date=now - timedelta(days=60),
            scope="Tabletop walkthrough of ransomware attack response and recovery procedures",
            test_type="Tabletop",
            rto_target=240,  # 4 hours
            rpo_target=60,  # 1 hour
            rto_achieved=None,
            rpo_achieved=None,
            result=DRTestResult.PARTIAL,
            findings="Team identified gaps in communication chain and backup verification process",
            action_items=[
                {"item": "Establish out-of-band communication channel", "owner": "Security Team", "due_date": (now - timedelta(days=30)).isoformat(), "status": "COMPLETED"},
                {"item": "Weekly backup integrity verification", "owner": "Infrastructure Team", "due_date": (now - timedelta(days=45)).isoformat(), "status": "COMPLETED"},
                {"item": "Update incident response playbook", "owner": "Security Team", "due_date": (now + timedelta(days=15)).isoformat(), "status": "OPEN"},
            ],
            participants=["Executive Team", "Security Team", "Legal", "Communications"],
            conducted_by=user_id,
        ),
    ]
    
    for dr_test in dr_tests:
        db.add(dr_test)
    
    db.flush()
    return dr_tests


def create_sample_audit_logs(db: Session, org_id: uuid.UUID, users: dict) -> List[AuditLog]:
    """Create sample audit log entries."""
    now = datetime.utcnow()
    
    audit_logs = [
        AuditLog(
            org_id=org_id,
            actor_user_id=users["superadmin"].id,
            actor_email=users["superadmin"].email,
            actor_ip="10.0.1.50",
            action=AuditAction.LOGIN_SUCCESS,
            timestamp=now - timedelta(days=1, hours=8),
        ),
        AuditLog(
            org_id=org_id,
            actor_user_id=users["ops_manager"].id,
            actor_email=users["ops_manager"].email,
            actor_ip="10.0.1.51",
            action=AuditAction.LOGIN_SUCCESS,
            timestamp=now - timedelta(days=1, hours=7),
        ),
        AuditLog(
            org_id=org_id,
            actor_user_id=users["ops_manager"].id,
            actor_email=users["ops_manager"].email,
            actor_ip="10.0.1.51",
            action=AuditAction.INCIDENT_CREATE,
            entity_type="incident",
            metadata={"title": "API Latency Spike"},
            timestamp=now - timedelta(hours=2),
        ),
        AuditLog(
            org_id=org_id,
            actor_user_id=users["ops_manager"].id,
            actor_email=users["ops_manager"].email,
            actor_ip="10.0.1.51",
            action=AuditAction.CHANGE_CREATE,
            entity_type="change",
            metadata={"title": "Upgrade PostgreSQL to v16"},
            timestamp=now - timedelta(hours=4),
        ),
        AuditLog(
            org_id=org_id,
            actor_user_id=users["compliance_lead"].id,
            actor_email=users["compliance_lead"].email,
            actor_ip="10.0.1.52",
            action=AuditAction.LOGIN_SUCCESS,
            timestamp=now - timedelta(days=1, hours=6),
        ),
        AuditLog(
            org_id=org_id,
            actor_user_id=users["compliance_lead"].id,
            actor_email=users["compliance_lead"].email,
            actor_ip="10.0.1.52",
            action=AuditAction.CONTROL_REVIEW,
            entity_type="control",
            metadata={"control_id": "AC-1", "status": "COMPLIANT"},
            timestamp=now - timedelta(days=1, hours=5),
        ),
        AuditLog(
            org_id=org_id,
            actor_user_id=users["compliance_lead"].id,
            actor_email=users["compliance_lead"].email,
            actor_ip="10.0.1.52",
            action=AuditAction.DR_TEST_CREATE,
            entity_type="dr_test",
            metadata={"title": "Q4 2025 Full DR Test"},
            timestamp=now - timedelta(days=45),
        ),
        AuditLog(
            org_id=org_id,
            actor_email="unknown@attacker.com",
            actor_ip="203.0.113.50",
            action=AuditAction.LOGIN_FAILED,
            metadata={"reason": "Invalid credentials"},
            timestamp=now - timedelta(hours=12),
        ),
    ]
    
    for log in audit_logs:
        db.add(log)
    
    db.flush()
    return audit_logs


def seed_database():
    """Main function to seed the database."""
    print("=" * 60)
    print("SynOPS360 Database Seeding")
    print("=" * 60)
    
    # Create tables
    print("\n[1/8] Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("      Tables created successfully")
    
    db = SessionLocal()
    
    try:
        # Check if already seeded
        existing_org = db.query(Organization).filter(
            Organization.slug == "syntegral-demo"
        ).first()
        
        if existing_org:
            print("\n⚠️  Database already seeded. Skipping...")
            return
        
        # Create organization
        print("\n[2/8] Creating demo organization...")
        org = create_demo_org(db)
        print(f"      Created: {org.name}")
        
        # Create users
        print("\n[3/8] Creating demo users...")
        users = create_demo_users(db, org.id)
        for key, user in users.items():
            print(f"      Created: {user.email} ({user.role.value})")
        
        # Create incidents
        print("\n[4/8] Creating sample incidents...")
        incidents = create_sample_incidents(db, org.id, users["ops_manager"].id)
        print(f"      Created {len(incidents)} incidents")
        
        # Create changes
        print("\n[5/8] Creating sample changes...")
        changes = create_sample_changes(db, org.id, users["ops_manager"].id, users["superadmin"].id)
        print(f"      Created {len(changes)} changes")
        
        # Create controls
        print("\n[6/8] Creating sample controls...")
        controls = create_sample_controls(db, org.id, users["compliance_lead"].id)
        print(f"      Created {len(controls)} controls")
        
        # Create evidence
        print("\n[6/8] Creating sample evidence...")
        evidence = create_sample_evidence(db, org.id, users["compliance_lead"].id, controls)
        print(f"      Created {len(evidence)} evidence records")
        
        # Create DR tests
        print("\n[7/8] Creating sample DR tests...")
        dr_tests = create_sample_dr_tests(db, org.id, users["compliance_lead"].id)
        print(f"      Created {len(dr_tests)} DR tests")
        
        # Create audit logs
        print("\n[8/8] Creating sample audit logs...")
        audit_logs = create_sample_audit_logs(db, org.id, users)
        print(f"      Created {len(audit_logs)} audit log entries")
        
        # Commit all changes
        db.commit()
        
        print("\n" + "=" * 60)
        print("✅ Database seeding completed successfully!")
        print("=" * 60)
        print("\nDemo Accounts:")
        print("-" * 60)
        print("| Email                              | Role             |")
        print("-" * 60)
        print("| superadmin@syntegral.demo          | SUPERADMIN       |")
        print("| ops.manager@syntegral.demo         | OPS_MANAGER      |")
        print("| compliance.lead@syntegral.demo     | COMPLIANCE_LEAD  |")
        print("| viewer@syntegral.demo              | VIEWER           |")
        print("-" * 60)
        print("Password for all accounts: Syn360!Demo1")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
