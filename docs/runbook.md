# SynOPS360 Runbook

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 18+ (for local frontend development)
- Python 3.11+ (for local backend development)
- PostgreSQL 16 (via Docker or local install)

### Starting the Platform

```bash
# Clone the repository
git clone https://github.com/syntegral/synops360.git
cd synops360

# Copy environment file
cp .env.example .env

# Start all services
docker compose up -d

# Seed demo data
docker compose run --rm seed

# Access the application
# Frontend: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

### Demo Accounts

| Role | Email | Password |
|------|-------|----------|
| Super Admin | superadmin@syntegral.demo | Syn360!Demo1 |
| Ops Manager | ops.manager@syntegral.demo | Syn360!Demo1 |
| Compliance Lead | compliance.lead@syntegral.demo | Syn360!Demo1 |
| Viewer | viewer@syntegral.demo | Syn360!Demo1 |

---

## Development Setup

### Backend Development

```bash
# Navigate to API directory
cd services/api

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -e ".[dev]"

# Run with hot reload
uvicorn syn360_api.main:app --reload --port 8000
```

### Frontend Development

```bash
# Navigate to web directory
cd apps/web

# Install dependencies
npm install

# Run development server
npm run dev
```

### Running Tests

```bash
# Backend tests
cd services/api
pytest

# Frontend tests
cd apps/web
npm test
```

---

## Common Operations

### Database Operations

```bash
# Access PostgreSQL CLI
docker compose exec db psql -U syn360 -d syn360_db

# View tables
\dt

# Query incidents
SELECT identifier, title, severity, status FROM incidents;

# Backup database
docker compose exec db pg_dump -U syn360 syn360_db > backup.sql

# Restore database
cat backup.sql | docker compose exec -T db psql -U syn360 syn360_db
```

### Log Access

```bash
# View API logs
docker compose logs -f api

# View all logs
docker compose logs -f

# Filter by time
docker compose logs --since 1h api
```

### Container Management

```bash
# Restart a service
docker compose restart api

# Rebuild and restart
docker compose up -d --build api

# Stop all services
docker compose down

# Stop and remove volumes (CAUTION: deletes data)
docker compose down -v
```

---

## Troubleshooting

### API Not Starting

**Symptom**: API container exits immediately

**Diagnosis**:
```bash
docker compose logs api
```

**Common Causes**:
1. Database not ready - Wait for DB to start
2. Missing environment variables - Check .env file
3. Port conflict - Change API_PORT in .env

**Resolution**:
```bash
# Ensure DB is healthy first
docker compose up -d db
sleep 10
docker compose up -d api
```

### Authentication Failures

**Symptom**: "Invalid credentials" on valid login

**Diagnosis**:
```bash
# Check if user exists
docker compose exec db psql -U syn360 -d syn360_db -c \
  "SELECT email, is_active FROM users WHERE email = 'superadmin@syntegral.demo';"
```

**Resolution**:
```bash
# Re-run seed script
docker compose run --rm seed
```

### Frontend Can't Connect to API

**Symptom**: Network errors in browser console

**Diagnosis**:
1. Check API is running: `curl http://localhost:8000/health`
2. Check CORS settings in .env
3. Verify NEXT_PUBLIC_API_URL in frontend .env

**Resolution**:
```bash
# Ensure API URL is correct
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1" >> apps/web/.env.local
npm run dev
```

### Slow Performance

**Symptom**: Pages load slowly

**Diagnosis**:
```bash
# Check database query times
docker compose exec db psql -U syn360 -d syn360_db -c \
  "SELECT query, calls, mean_time FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"
```

**Resolution**:
1. Add database indexes for frequently queried columns
2. Enable query result caching
3. Increase container resource limits

---

## Operational Procedures

### Creating a Backup

```bash
# Full backup script
#!/bin/bash
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="./backups"

mkdir -p $BACKUP_DIR

# Database backup
docker compose exec -T db pg_dump -U syn360 syn360_db | gzip > $BACKUP_DIR/db_$TIMESTAMP.sql.gz

# Application config backup
tar -czvf $BACKUP_DIR/config_$TIMESTAMP.tar.gz .env docker-compose.yml

echo "Backup completed: $BACKUP_DIR/*_$TIMESTAMP.*"
```

### Restoring from Backup

```bash
# Stop services
docker compose down

# Restore database
gunzip -c backup_file.sql.gz | docker compose exec -T db psql -U syn360 syn360_db

# Restart services
docker compose up -d
```

### Upgrading the Platform

```bash
# Pull latest code
git pull origin main

# Rebuild containers
docker compose build

# Run database migrations
docker compose run --rm api alembic upgrade head

# Restart services
docker compose up -d
```

### Health Checks

```bash
# API health
curl http://localhost:8000/health

# Database connectivity
curl http://localhost:8000/health/ready

# Expected response:
# {"status": "healthy", "database": "connected", "timestamp": "..."}
```

---

## Security Operations

### Rotating JWT Secret

1. Generate new secret:
   ```bash
   openssl rand -hex 32
   ```

2. Update .env:
   ```
   JWT_SECRET_KEY=<new_secret>
   ```

3. Restart API:
   ```bash
   docker compose restart api
   ```

4. Note: All existing sessions will be invalidated

### Reviewing Audit Logs

```bash
# View recent login attempts
docker compose exec db psql -U syn360 -d syn360_db -c \
  "SELECT created_at, action, user_name, ip_address 
   FROM audit_logs 
   WHERE action IN ('LOGIN', 'LOGOUT') 
   ORDER BY created_at DESC 
   LIMIT 50;"

# Export audit logs
docker compose exec db psql -U syn360 -d syn360_db -c \
  "COPY (SELECT * FROM audit_logs WHERE created_at > NOW() - INTERVAL '7 days') 
   TO STDOUT WITH CSV HEADER;" > audit_export.csv
```

### Disabling a User Account

```bash
docker compose exec db psql -U syn360 -d syn360_db -c \
  "UPDATE users SET is_active = false WHERE email = 'user@example.com';"
```

---

## Monitoring

### Key Metrics to Watch

| Metric | Warning Threshold | Critical Threshold |
|--------|-------------------|-------------------|
| API Response Time | > 500ms | > 2000ms |
| Error Rate | > 1% | > 5% |
| Database Connections | > 80% pool | > 95% pool |
| Memory Usage | > 80% | > 95% |
| Disk Usage | > 80% | > 95% |

### Setting Up Alerts

For production deployments, integrate with your monitoring system:

- **Prometheus**: Metrics endpoint at `/metrics`
- **Grafana**: Dashboard templates in `docs/grafana/`
- **PagerDuty**: Webhook integration available

---

## Contact & Escalation

### Support Tiers

| Tier | Response Time | Contact |
|------|---------------|---------|
| L1 - General Support | < 4 hours | support@syntegral.demo |
| L2 - Technical Issues | < 2 hours | devops@syntegral.demo |
| L3 - Critical/Security | < 30 mins | oncall@syntegral.demo |

### Escalation Path

1. Create incident in SynOPS360
2. Contact L1 support
3. If unresolved after 1 hour, escalate to L2
4. For security issues, immediately contact L3
