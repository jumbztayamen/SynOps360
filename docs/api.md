# SynOPS360 API Reference

## Base URL

```
Development: http://localhost:8000/api/v1
Production:  https://api.synops360.example.com/api/v1
```

## Authentication

All API endpoints (except `/auth/login`) require a valid JWT token in the Authorization header:

```
Authorization: Bearer <access_token>
```

---

## Auth Endpoints

### POST /auth/login

Authenticate user and receive tokens.

**Request Body** (form-urlencoded):
```
username: string (email)
password: string
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 900,
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "display_name": "John Doe",
    "role": "OPS_MANAGER",
    "organization_id": "uuid",
    "organization_name": "Acme Corp"
  }
}
```

### POST /auth/refresh

Refresh access token using refresh token.

**Request Body**:
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Response** (200 OK):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 900
}
```

### GET /auth/me

Get current authenticated user.

**Response** (200 OK):
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "display_name": "John Doe",
  "role": "OPS_MANAGER",
  "organization_id": "uuid",
  "organization_name": "Acme Corp",
  "is_active": true
}
```

### POST /auth/logout

Invalidate refresh token.

**Request Body**:
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

---

## Dashboard Endpoints

### GET /dashboard/

Get dashboard KPIs and recent activity.

**Response** (200 OK):
```json
{
  "kpis": {
    "open_incidents": 5,
    "open_incidents_change": -10.5,
    "pending_changes": 12,
    "pending_changes_change": 5.2,
    "control_effectiveness": 87.5,
    "control_effectiveness_change": 2.1,
    "mttr_hours": 4.2,
    "mttr_change": -15.0
  },
  "recent_incidents": [...],
  "recent_changes": [...],
  "incidents_by_severity": [
    {"severity": "CRITICAL", "count": 1},
    {"severity": "HIGH", "count": 3}
  ],
  "changes_by_status": [
    {"status": "APPROVED", "count": 5},
    {"status": "SUBMITTED", "count": 3}
  ]
}
```

---

## Incident Endpoints

### GET /ops/incidents

List incidents with pagination and filtering.

**Query Parameters**:
- `page` (int, default: 1)
- `size` (int, default: 10, max: 100)
- `search` (string, optional)
- `severity` (enum: CRITICAL, HIGH, MEDIUM, LOW)
- `status` (enum: OPEN, INVESTIGATING, IDENTIFIED, MONITORING, RESOLVED, CLOSED)

**Response** (200 OK):
```json
{
  "items": [
    {
      "id": "uuid",
      "identifier": "INC-000001",
      "title": "Production database outage",
      "description": "...",
      "severity": "CRITICAL",
      "status": "INVESTIGATING",
      "impact": "HIGH",
      "affected_services": ["API", "Web"],
      "assigned_to_id": "uuid",
      "assigned_to_name": "John Doe",
      "created_at": "2024-01-15T10:30:00Z",
      "updated_at": "2024-01-15T11:00:00Z",
      "resolved_at": null
    }
  ],
  "total": 50,
  "page": 1,
  "size": 10,
  "pages": 5
}
```

### POST /ops/incidents

Create a new incident.

**Request Body**:
```json
{
  "title": "Production database outage",
  "description": "Database server is not responding",
  "severity": "CRITICAL",
  "impact": "HIGH",
  "affected_services": ["API", "Web"],
  "assigned_to_id": "uuid"
}
```

### GET /ops/incidents/{id}

Get incident details.

### PUT /ops/incidents/{id}

Update an incident.

### DELETE /ops/incidents/{id}

Delete an incident (SUPERADMIN only).

---

## Change Endpoints

### GET /ops/changes

List change requests.

**Query Parameters**:
- `page`, `size`, `search`
- `change_type` (enum: STANDARD, NORMAL, EMERGENCY)
- `risk_level` (enum: LOW, MEDIUM, HIGH, CRITICAL)
- `status` (enum: DRAFT, SUBMITTED, APPROVED, REJECTED, SCHEDULED, IN_PROGRESS, COMPLETED, FAILED, ROLLED_BACK)

### POST /ops/changes

Create a new change request.

**Request Body**:
```json
{
  "title": "Update API server configuration",
  "description": "Increase connection pool size",
  "change_type": "NORMAL",
  "justification": "Performance improvement",
  "rollback_plan": "Revert config file",
  "scheduled_start": "2024-01-20T02:00:00Z",
  "scheduled_end": "2024-01-20T04:00:00Z",
  "affected_services": ["API"]
}
```

### POST /ops/changes/{id}/submit

Submit change for approval.

### POST /ops/changes/{id}/approve

Approve a change request.

### POST /ops/changes/{id}/reject

Reject a change request.

---

## Governance Endpoints

### GET /governance/controls

List compliance controls.

### POST /governance/controls

Create a control.

### GET /governance/evidence

List evidence records.

### POST /governance/evidence

Upload evidence.

### GET /governance/dr-tests

List DR/BCP tests.

### POST /governance/dr-tests

Schedule a DR test.

---

## Directory Endpoints

### GET /directory/

List organization users.

**Query Parameters**:
- `page`, `size`, `search`
- `role` (enum: SUPERADMIN, OPS_MANAGER, COMPLIANCE_LEAD, VIEWER)

---

## Audit Endpoints

### GET /audit/

List audit log entries.

**Query Parameters**:
- `page`, `size`, `search`
- `action` (enum: CREATE, UPDATE, DELETE, VIEW, LOGIN, LOGOUT, EXPORT, APPROVE, REJECT)
- `entity_type` (string)
- `user_id` (uuid)
- `start_date` (datetime)
- `end_date` (datetime)

---

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message describing what went wrong",
  "code": "ERROR_CODE"
}
```

### Common Error Codes

| Status | Code | Description |
|--------|------|-------------|
| 400 | VALIDATION_ERROR | Request validation failed |
| 401 | UNAUTHORIZED | Invalid or missing authentication |
| 403 | FORBIDDEN | Insufficient permissions |
| 404 | NOT_FOUND | Resource not found |
| 409 | CONFLICT | Resource already exists |
| 429 | RATE_LIMITED | Too many requests |
| 500 | INTERNAL_ERROR | Server error |

---

## Rate Limits

| Endpoint | Limit |
|----------|-------|
| POST /auth/login | 5 requests/minute |
| POST /auth/refresh | 10 requests/minute |
| All other endpoints | 100 requests/minute |
