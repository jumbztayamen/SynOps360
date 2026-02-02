# SynOPS360 Architecture

## Overview

SynOPS360 is a modular, cloud-native operations and governance dashboard platform designed for enterprise environments. It provides comprehensive visibility into operational health, incident management, change control, and compliance governance.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Load Balancer                             │
│                    (nginx / AWS ALB)                             │
└───────────────────────────┬─────────────────────────────────────┘
                            │
            ┌───────────────┴───────────────┐
            │                               │
    ┌───────▼───────┐             ┌─────────▼─────────┐
    │   Frontend    │             │     Backend       │
    │  (Next.js)    │◄──────────►│    (FastAPI)      │
    │   Port 3000   │   REST      │    Port 8000      │
    └───────────────┘   API       └─────────┬─────────┘
                                            │
                                  ┌─────────▼─────────┐
                                  │   PostgreSQL      │
                                  │   Port 5432       │
                                  └───────────────────┘
```

## Component Overview

### Frontend (Next.js 14)

- **Framework**: Next.js 14 with App Router
- **Language**: TypeScript
- **Styling**: TailwindCSS with shadcn/ui components
- **State Management**: TanStack Query for server state
- **Authentication**: JWT tokens with refresh mechanism

Key directories:
- `src/app/` - Next.js App Router pages and layouts
- `src/components/` - Reusable UI components
- `src/lib/` - Utility functions and API client

### Backend (FastAPI)

- **Framework**: FastAPI with Python 3.11+
- **ORM**: SQLAlchemy 2.0 with async support
- **Database**: PostgreSQL 16
- **Authentication**: JWT with Argon2 password hashing
- **Rate Limiting**: slowapi

Key modules:
- `models/` - SQLAlchemy ORM models
- `schemas/` - Pydantic validation schemas
- `routers/` - API endpoint handlers
- `services/` - Business logic services

## Data Flow

### Authentication Flow

```
1. User submits credentials → POST /api/v1/auth/login
2. Backend validates credentials → Returns JWT access + refresh tokens
3. Frontend stores tokens → localStorage
4. Subsequent requests include → Authorization: Bearer <token>
5. Token expiry → Automatic refresh via /api/v1/auth/refresh
```

### Request Flow

```
1. User action → Frontend component
2. API call via TanStack Query → api.ts helper
3. Request hits FastAPI router → deps.py validates auth
4. Router calls service layer → Business logic
5. Service interacts with DB → SQLAlchemy ORM
6. Response returns → JSON serialized via Pydantic
7. Frontend updates → React re-render
```

## Database Schema

### Core Entities

- **Organization**: Multi-tenant root entity
- **User**: Authentication and authorization
- **Incident**: Operational incidents (ITSM)
- **Change**: Change requests (CAB process)
- **Control**: Compliance control register
- **Evidence**: Audit evidence artifacts
- **DRTest**: DR/BCP test records
- **AuditLog**: System-wide activity log

### Relationships

```
Organization 1:N User
Organization 1:N Incident
Organization 1:N Change
Organization 1:N Control
Control 1:N Evidence
Organization 1:N DRTest
User 1:N AuditLog
```

## Security Architecture

### Authentication

- JWT access tokens (15 min expiry)
- JWT refresh tokens (7 day expiry)
- Argon2id password hashing
- Rate limiting on auth endpoints

### Authorization (RBAC)

| Role | Dashboard | Incidents | Changes | Controls | Evidence | DR Tests | Audit |
|------|-----------|-----------|---------|----------|----------|----------|-------|
| SUPERADMIN | Full | Full | Full | Full | Full | Full | Full |
| OPS_MANAGER | View | CRUD | CRUD | View | View | CRUD | View |
| COMPLIANCE_LEAD | View | View | View | CRUD | CRUD | View | Full |
| VIEWER | View | View | View | View | View | View | - |

### Security Headers

- Content-Security-Policy
- X-Frame-Options: DENY
- X-Content-Type-Options: nosniff
- Referrer-Policy: strict-origin-when-cross-origin

## Deployment Architecture

### Development

```bash
docker compose up -d    # Start all services
make dev-api           # Run API with hot reload
make dev-web           # Run frontend with hot reload
```

### Production

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Scaling Considerations

- Frontend: Horizontal scaling via container replicas
- Backend: Horizontal scaling with shared session store (Redis)
- Database: PostgreSQL with read replicas for heavy read loads
- Caching: Redis for session and API response caching

## Monitoring & Observability

### Logging

- Structured JSON logs
- Log levels: DEBUG, INFO, WARNING, ERROR
- Correlation IDs for request tracing

### Metrics

- API response times
- Error rates by endpoint
- Active user sessions
- Database query performance

### Health Checks

- `/health` - Basic liveness probe
- `/health/ready` - Readiness with dependency checks

## Integration Points

### Current Integrations

- PostgreSQL for data persistence
- Docker for containerization

### Future Integration Options

- SSO/SAML for enterprise authentication
- ServiceNow for ITSM ticket sync
- Jira for change management
- Splunk/ELK for log aggregation
- PagerDuty for alerting
