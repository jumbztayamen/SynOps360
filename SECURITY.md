# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.x.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

We take security seriously at Syntegral. If you discover a security vulnerability within SynOPS360, please follow these steps:

### Do NOT

- Open a public GitHub issue for security vulnerabilities
- Disclose the vulnerability publicly before it has been addressed

### Do

1. **Email us directly** at security@syntegral.io with:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Any suggested fixes (optional)

2. **Allow time for response** - We aim to respond within 48 hours

3. **Coordinate disclosure** - Work with us to establish a timeline for public disclosure

## Security Measures Implemented

### Authentication & Authorization
- JWT tokens with short expiration (15 minutes access, 7 days refresh)
- Password hashing using Argon2id
- Role-based access control (RBAC)
- Organization-level data isolation

### API Security
- Rate limiting on authentication endpoints
- CORS restrictions
- Input validation with Pydantic/Zod
- SQL injection prevention via ORM

### Audit & Monitoring
- Comprehensive audit logging
- Login attempt tracking
- Sensitive action logging

### Infrastructure
- No secrets in code repository
- Environment-based configuration
- Docker security best practices

## Security Configuration

### Environment Variables

Never commit sensitive values. Use `.env.example` as a template:

```bash
# Generate secure secrets
openssl rand -hex 32  # For JWT_SECRET
openssl rand -hex 32  # For REFRESH_SECRET
```

### Production Recommendations

1. **Use HTTPS** - Always deploy behind TLS termination
2. **Rotate secrets** - Implement secret rotation policies
3. **Database encryption** - Enable encryption at rest
4. **Network isolation** - Use private networks for database
5. **Regular updates** - Keep dependencies updated

## Acknowledgments

We appreciate responsible disclosure and will acknowledge security researchers who help us improve our platform.
