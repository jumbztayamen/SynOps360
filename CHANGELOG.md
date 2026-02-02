# Changelog

All notable changes to SynOPS360 will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-02-02

### Added

#### Authentication & Authorization
- JWT-based authentication with access and refresh tokens
- Role-based access control (SUPERADMIN, OPS_MANAGER, COMPLIANCE_LEAD, VIEWER)
- Password hashing with Argon2
- Login rate limiting
- Multi-tenant organization model

#### Operations Dashboard
- Real-time availability metrics widget
- Open incidents counter
- MTTR (Mean Time To Recovery) tracking
- Pending changes approval widget
- DR test status indicator
- Time filter (24h, 7d, 30d)
- System health status page
- Risk banner for failed DR tests

#### ITSM Lite Module
- Incident management (CRUD)
  - Severity levels (Sev0-Sev4)
  - Status tracking
  - Service impact mapping
  - Timeline notes
- Change management (CRUD)
  - Risk scoring (0-100)
  - Change window scheduling
  - Rollback plan documentation
  - CAB approval workflow
- Search and filtering capabilities

#### Compliance & Governance Module
- Controls register with owner assignment
- Review status tracking
- Evidence log (metadata storage)
- DR/BCP test records
  - RTO/RPO target vs achieved
  - Pass/fail status
  - Action items tracking

#### Directory Module
- Staff/Partner listing
- Role and status display
- synID integration placeholder

#### Audit Log
- Append-only activity logging
- Login tracking
- CRUD operation logging
- Filter by actor, action type, date range

#### Infrastructure
- Docker Compose setup
- PostgreSQL database
- Alembic migrations
- GitHub Actions CI pipeline
- Comprehensive seed data

### Security
- CORS protection
- Input validation
- SQL injection prevention
- Audit trail for sensitive actions
- No secrets in codebase

## [Unreleased]

### Planned
- synID integration
- Payments module
- Farmer-to-factory ops module
- Advanced reporting
- Email notifications
- SSO integration
