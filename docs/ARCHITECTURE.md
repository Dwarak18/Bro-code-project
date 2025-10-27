# ARCHITECTURE.md - System Design Documentation

## Overview

The Vulnerability Analyzer is a FastAPI-based backend system designed to analyze source code for common security vulnerabilities using Semgrep as the core analysis engine.

## Architecture Layers

### 1. **Presentation Layer** (API Routes)
- FastAPI routers handle HTTP requests
- Automatic OpenAPI documentation generation
- CORS middleware for cross-origin requests
- Error handling middleware for consistent responses

**Key Files:**
- `app/api/routes/analyze.py` - Analysis endpoint
- `app/api/routes/results.py` - Results endpoints

### 2. **Business Logic Layer** (Services)
- `VulnerabilityDetector` class orchestrates analysis workflow
- Integrates with Semgrep for actual vulnerability detection
- Implements fallback pattern matching if Semgrep unavailable
- Classifies vulnerabilities by type and severity

**Key Files:**
- `app/services/vulnerability_detector.py`

### 3. **Data Layer** (Database)
- SQLAlchemy ORM for database abstraction
- PostgreSQL as primary database
- Three main models: User, Analysis, Vulnerability

**Key Files:**
- `app/db/models.py`
- `app/db/session.py`
- `app/db/base.py`

### 4. **Cross-Cutting Concerns**
- Configuration management (`app/core/config.py`)
- Security utilities (`app/core/security.py`)
- Logging infrastructure (`app/core/logging.py`)

## Data Models

```
User
├── id (PK)
├── email (unique)
├── username (unique)
├── hashed_password
├── is_active
├── created_at
└── analyses (relationship)

Analysis
├── id (PK, UUID)
├── user_id (FK)
├── code_content (Text)
├── language
├── filename
├── status (pending, completed, failed)
├── error_message
├── created_at
├── updated_at
└── vulnerabilities (relationship)

Vulnerability
├── id (PK)
├── analysis_id (FK)
├── vuln_type (sql_injection, xss, csrf, other)
├── severity (critical, high, medium, low)
├── line_number
├── column_number
├── message
├── matched_code
├── rule_id
└── created_at
```

## API Flow

### Analysis Endpoint (POST /api/v1/analyze)

```
Request
  ↓
Validate Input (Pydantic)
  ↓
Create Analysis Record (pending)
  ↓
Call VulnerabilityDetector.analyze_code()
  ├─ Run Semgrep (if available)
  │   └─ Parse results
  ├─ Fallback to Pattern Matching (if Semgrep fails)
  │   └─ Regex-based detection
  ├─ Classify vulnerabilities
  └─ Return structured list
  ↓
Store Vulnerabilities in Database
  ↓
Update Analysis Status (completed/failed)
  ↓
Return Analysis with Vulnerabilities
```

### Results Endpoint (GET /api/v1/results/{analysis_id})

```
Request with Analysis ID
  ↓
Query Database
  ↓
Load Analysis + Related Vulnerabilities
  ↓
Return Serialized Response (Pydantic)
```

## Vulnerability Detection Strategy

### Primary: Semgrep
- Enterprise-grade static analysis tool
- Pre-configured rules for common vulnerabilities
- Highly accurate, low false positives

### Secondary: Pattern Matching
- Regex-based fallback when Semgrep unavailable
- Covers common patterns:
  - SQL Injection: f-strings, concatenation
  - XSS: innerHTML, eval, document.write
  - CSRF: Missing token validation

## Security Implementation

### Authentication (Placeholder)
- JWT tokens with HS256 algorithm
- Expiration-based token lifecycle
- Password hashing with bcrypt

### Database Security
- Connection pooling with configurable limits
- SQL injection prevention via parameterized queries (SQLAlchemy)
- User isolation of analyses

### Input Validation
- Pydantic schemas validate all inputs
- Type checking at request boundary
- Size limits on code content

## Deployment Architecture

### Local Development
```
┌─────────────────────┐
│   FastAPI Server    │ (Port 8000)
│   (Hot Reload)      │
└──────────┬──────────┘
           │
           ↓
┌─────────────────────┐
│    PostgreSQL       │ (Port 5432)
│  (SQLite for tests) │
└─────────────────────┘
```

### Docker Compose
```
┌─────────────────────────────────────┐
│         Docker Network              │
│  ┌──────────────┐  ┌──────────────┐ │
│  │ API Service  │→ │  PostgreSQL  │ │
│  │ (Port 8000)  │  │ (Port 5432)  │ │
│  └──────────────┘  └──────────────┘ │
└─────────────────────────────────────┘
```

### Production Deployment (Future)
```
┌──────────────────────────────────────────────┐
│              Load Balancer                   │
└────────────────┬─────────────────────────────┘
                 ↓
┌──────────────────────────────────────────────┐
│    Container Orchestration (Kubernetes)      │
│  ┌──────────────────────────────────────────┐│
│  │ FastAPI Pods (Replicated)                ││
│  │ - Auto-scaling                           ││
│  │ - Health checks                          ││
│  │ - Rolling updates                        ││
│  └──────────────────────────────────────────┘│
│  ┌──────────────────────────────────────────┐│
│  │ PostgreSQL StatefulSet                   ││
│  │ - Persistent volumes                     ││
│  │ - Backups & replication                  ││
│  └──────────────────────────────────────────┘│
└──────────────────────────────────────────────┘
```

## Performance Optimization

### Database
- Connection pooling (10 connections, 20 overflow)
- Lazy loading of relationships
- Indexed queries on frequently searched fields

### Caching (Future)
- Redis for analysis result caching
- TTL-based invalidation
- Memcached for session data

### Async Processing (Future)
- Celery for long-running analyses
- Queue system for batch processing
- WebSocket for real-time status updates

## Testing Strategy

### Unit Tests
- Service layer: `test_vulnerability_detector.py`
- Security: `test_security.py`
- Configuration: `test_config.py`
- **Coverage Target**: >80%

### Integration Tests
- End-to-end API flows
- Database interaction
- Error handling scenarios

### Test Database
- SQLite for unit tests (fast, no setup)
- PostgreSQL for integration tests (real environment)

## CI/CD Pipeline

### Workflow: `.github/workflows/tests.yml`

1. **Lint Phase** (5 min)
   - Flake8 code quality checks
   - Black format verification

2. **Test Phase** (10 min)
   - Unit tests with coverage
   - Integration tests with PostgreSQL
   - Coverage reporting to Codecov

3. **Security Phase** (5 min)
   - Semgrep security audit
   - Artifact upload for review

4. **Status Report**
   - Pass/Fail indicators
   - Coverage badges

## Error Handling

### Exception Hierarchy
```
Exception
├── ValidationError (Input validation)
├── HTTPException (HTTP errors)
│   ├── 400 Bad Request
│   ├── 404 Not Found
│   └── 500 Internal Server Error
├── DatabaseError (DB operations)
└── AnalysisError (Analysis workflow)
```

### Global Exception Handler
- Logs all exceptions
- Returns consistent error responses
- No internal details leaked to client

## Monitoring & Observability

### Logging
- Structured logging with timestamps
- Log levels: DEBUG, INFO, WARNING, ERROR
- Centralized log output to stdout (Docker-compatible)

### Health Checks
- `/health` endpoint for load balancers
- Liveness probe for containers
- Readiness probe for traffic routing

## Scalability Considerations

### Horizontal Scaling
- Stateless API design (each request independent)
- Session data in database (not server memory)
- Load balancer friendly endpoints

### Vertical Scaling
- Connection pool tuning for more concurrent requests
- CPU-bound: Optimize Semgrep rules
- I/O-bound: Add more database connections

## Security Hardening

### Code Level
- Input validation via Pydantic
- SQL injection prevention via ORM
- XSS prevention via JSON responses (no HTML)

### Infrastructure Level
- Network isolation (Docker)
- Environment-based secrets
- HTTPS in production (TLS termination at load balancer)

### Operational Security
- Regular dependency updates
- Code review process (PR required)
- Secret rotation (automated in production)

## Future Enhancements

1. **Advanced Analysis**
   - Machine learning-based anomaly detection
   - Custom rule engine
   - Plugins for domain-specific vulnerabilities

2. **Performance**
   - Distributed Semgrep analysis
   - Result caching with Redis
   - Batch processing with Celery

3. **Scalability**
   - Kubernetes deployment
   - Multi-region replication
   - CDN for static content

4. **User Experience**
   - Web dashboard for result visualization
   - Email alerts for critical findings
   - API rate limiting per user

5. **Integration**
   - GitHub Actions plugin
   - GitLab CI integration
   - Webhook support for CI/CD pipelines

---

**Document Version**: 1.0  
**Last Updated**: October 27, 2024
