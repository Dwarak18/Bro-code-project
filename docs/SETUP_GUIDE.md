# SETUP_GUIDE.md - Complete Setup Instructions

## Prerequisites

Before getting started, ensure you have the following installed:

### Required
- **Python 3.10+** - [Download](https://www.python.org/downloads/)
  ```bash
  python --version  # Should show 3.10 or higher
  ```

- **Poetry** - Python package manager
  ```bash
  # Install Poetry
  curl -sSL https://install.python-poetry.org | python3 -
  
  # Verify installation
  poetry --version
  ```

### Optional (for Docker setup)
- **Docker** - [Download](https://www.docker.com/products/docker-desktop)
  ```bash
  docker --version
  docker-compose --version
  ```

### For development (optional)
- **Git** - [Download](https://git-scm.com/)
- **PostgreSQL Client** - For connecting to database directly
- **Postman** - [Download](https://www.postman.com/downloads/) (API testing)

---

## Option 1: Local Development Setup

### Step 1: Clone Repository

```bash
cd ~/Documents
git clone <repository-url>
cd Bro-code-project
```

### Step 2: Install Dependencies

Using Poetry (recommended):

```bash
# Install all dependencies from pyproject.toml
poetry install

# Verify installation
poetry run python --version
```

### Step 3: Set Up Environment

```bash
# Copy environment template
cp .env.example .env  # Create if needed

# Edit .env with your settings
nano .env  # or use your preferred editor
```

**Key variables:**
```env
DATABASE_URL=postgresql://analyzer:password@localhost:5432/vulnerabilities
DEBUG=True
LOG_LEVEL=INFO
```

### Step 4: Start PostgreSQL

#### Option A: Using Docker (Recommended)

```bash
# Start PostgreSQL container
docker run -d \
  --name postgres-vuln-analyzer \
  -e POSTGRES_USER=analyzer \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=vulnerabilities \
  -p 5432:5432 \
  -v postgres_data:/var/lib/postgresql/data \
  postgres:15-alpine

# Verify it's running
docker ps | grep postgres
```

#### Option B: Local PostgreSQL Installation

```bash
# On macOS with Homebrew
brew install postgresql@15
brew services start postgresql@15

# Create database
createdb -U postgres vulnerabilities

# Create user
psql -U postgres -c "CREATE USER analyzer WITH PASSWORD 'password';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE vulnerabilities TO analyzer;"
```

### Step 5: Initialize Database

```bash
# Run migrations (if using Alembic)
poetry run alembic upgrade head

# Or create tables directly
poetry run python -c "from app.db.base import Base; from app.db.session import engine; Base.metadata.create_all(bind=engine)"
```

### Step 6: Install Semgrep (Optional)

```bash
# Install Semgrep for better vulnerability detection
poetry run pip install semgrep

# Verify installation
poetry run semgrep --version

# Update rules
poetry run semgrep --update
```

### Step 7: Start FastAPI Server

```bash
# Run development server with auto-reload
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# You should see:
# INFO:     Uvicorn running on http://0.0.0.0:8000
# INFO:     Application startup complete
```

### Step 8: Verify Installation

In a new terminal:

```bash
# Health check
curl http://localhost:8000/health

# Should return:
# {"status":"healthy","version":"0.1.0"}

# View API documentation
open http://localhost:8000/docs
```

---

## Option 2: Docker Compose Setup (Recommended)

### Step 1: Clone Repository

```bash
cd ~/Documents
git clone <repository-url>
cd Bro-code-project
```

### Step 2: Build and Start Containers

```bash
# Start PostgreSQL and FastAPI
docker-compose up -d

# View logs
docker-compose logs -f api

# Expected output:
# api_1      | INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 3: Verify Services

```bash
# Check running containers
docker-compose ps

# Test API
curl http://localhost:8000/health

# View database
docker-compose exec postgres psql -U analyzer -d vulnerabilities -c "\dt"
```

### Step 4: Stop Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clean up database)
docker-compose down -v
```

---

## Configuration

### Environment Variables

Create `.env` file in project root:

```env
# Application
APP_NAME="Vulnerability Analyzer"
APP_VERSION=0.1.0
DEBUG=True
API_V1_STR=/api/v1

# Database Configuration
# Local PostgreSQL
DATABASE_URL=postgresql://analyzer:password@localhost:5432/vulnerabilities

# Docker Compose
# DATABASE_URL=postgresql://analyzer:password@postgres:5432/vulnerabilities

# Security
SECRET_KEY=your-super-secret-key-change-in-production-minimum-32-characters
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Semgrep
SEMGREP_TIMEOUT=300
SEMGREP_RULES_PATH=./semgrep_rules

# Logging
LOG_LEVEL=INFO
```

---

## Running Tests

### Run All Tests

```bash
# Run all tests with coverage
poetry run pytest --cov=app --cov-report=html

# View coverage report
open htmlcov/index.html
```

### Run Specific Tests

```bash
# Unit tests only
poetry run pytest app/tests/unit/ -v

# Integration tests only
poetry run pytest app/tests/integration/ -v

# Single test file
poetry run pytest app/tests/unit/test_vulnerability_detector.py -v

# Single test function
poetry run pytest app/tests/unit/test_vulnerability_detector.py::TestVulnerabilityDetector::test_sql_injection_detection -v
```

### Watch Mode (Auto-rerun on changes)

```bash
poetry run pytest-watch app/tests/ -- --cov=app
```

---

## Code Quality

### Format Code

```bash
# Auto-format with Black
poetry run black app/

# Check formatting without changing
poetry run black --check app/
```

### Lint Code

```bash
# Check with Flake8
poetry run flake8 app/

# Get detailed report
poetry run flake8 app/ --statistics
```

### Set Up Pre-commit Hooks

```bash
# Install pre-commit hooks
poetry run pre-commit install

# Run on all files
poetry run pre-commit run --all-files

# Hooks will now run automatically on git commit
git add .
git commit -m "My changes"  # Hooks run here
```

---

## API Usage Examples

### 1. Analyze Python Code with SQL Injection

```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "code_content": "def query_user(user_id):\n    query = f\"SELECT * FROM users WHERE id = {user_id}\"\n    return db.execute(query)",
    "language": "python",
    "filename": "app.py"
  }'
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": 1,
  "language": "python",
  "status": "completed",
  "vulnerabilities": [
    {
      "vuln_type": "sql_injection",
      "severity": "high",
      "line_number": 2,
      "message": "SQL Injection via f-string formatting"
    }
  ]
}
```

Save the `id` for later queries.

### 2. Get Analysis Results

```bash
# Replace with actual analysis ID from step 1
ANALYSIS_ID="550e8400-e29b-41d4-a716-446655440000"

curl http://localhost:8000/api/v1/results/$ANALYSIS_ID
```

### 3. Get Vulnerability Summary

```bash
curl http://localhost:8000/api/v1/results/$ANALYSIS_ID/summary
```

**Response:**
```json
{
  "total": 1,
  "critical": 0,
  "high": 1,
  "medium": 0,
  "low": 0,
  "by_type": {
    "sql_injection": 1
  }
}
```

---

## Using Postman

### Import Collection

1. Open Postman
2. Click "Import"
3. Select `Postman_Collection.json` from project root
4. Collections imported successfully

### Set Variables

In Postman:
1. Go to "Variables" (top right)
2. Set `base_url` = `http://localhost:8000`
3. Set `analysis_id` = (from analyze response)

### Run Requests

- **Health Check**: GET /health
- **Analyze Code**: POST /api/v1/analyze
- **Get Results**: GET /api/v1/results/{analysis_id}
- **Get Summary**: GET /api/v1/results/{analysis_id}/summary

---

## Troubleshooting

### Issue: Port 8000 Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use a different port
poetry run uvicorn app.main:app --port 8001
```

### Issue: PostgreSQL Connection Failed

```bash
# Check if PostgreSQL is running
docker ps | grep postgres
# or
brew services list | grep postgres

# Test connection
psql -U analyzer -d vulnerabilities -h localhost

# If using Docker, check container logs
docker logs postgres-vuln-analyzer
```

### Issue: Dependencies Not Found

```bash
# Reinstall all dependencies
poetry install --no-cache

# Clear Poetry cache
poetry cache clear . --all

# Try installing again
poetry install
```

### Issue: Tests Failing

```bash
# Make sure PostgreSQL is running (for integration tests)
docker run -d -p 5432:5432 postgres:15-alpine

# Clear test database
rm -f test.db

# Run tests with verbose output
poetry run pytest -vvs app/tests/

# Check specific error
poetry run pytest app/tests/unit/ -v --tb=short
```

### Issue: Semgrep Not Found

```bash
# Install Semgrep
poetry run pip install semgrep

# Or via system package manager
brew install semgrep

# Verify installation
which semgrep
semgrep --version
```

---

## Database Management

### Access Database Directly

```bash
# Using Docker Compose
docker-compose exec postgres psql -U analyzer -d vulnerabilities

# Using local PostgreSQL
psql -U analyzer -d vulnerabilities -h localhost

# Once connected, try:
\dt                    # List tables
SELECT * FROM users;   # Query data
\q                     # Quit
```

### Backup Database

```bash
# Using Docker
docker-compose exec postgres pg_dump -U analyzer vulnerabilities > backup.sql

# Restore from backup
docker-compose exec -T postgres psql -U analyzer vulnerabilities < backup.sql
```

### Reset Database

```bash
# Drop and recreate (careful!)
docker-compose down -v
docker-compose up -d postgres

# Or via psql
psql -U analyzer -d vulnerabilities -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
```

---

## Development Workflow

### Create Feature Branch

```bash
git checkout -b feature/new-vulnerability-type
```

### Make Changes

```bash
# Edit files
nano app/services/vulnerability_detector.py

# Test changes
poetry run pytest app/tests/

# Format code
poetry run black app/

# Lint code
poetry run flake8 app/
```

### Commit Changes

```bash
git add app/
git commit -m "Add detection for new vulnerability type"
```

### Push and Create PR

```bash
git push origin feature/new-vulnerability-type

# Then create PR on GitHub
```

---

## Performance Tips

### Development Mode

```bash
# Enable SQLAlchemy query logging
SQLALCHEMY_ECHO=True poetry run uvicorn app.main:app --reload
```

### Production Considerations

```bash
# Disable debug mode
DEBUG=False

# Use ASGI server (production)
poetry run gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker

# Or use uvicorn with multiple workers
poetry run uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000
```

### Database Optimization

```bash
# Index frequently searched columns
poetry run alembic revision --autogenerate -m "Add indexes"

# Analyze query performance
SQLALCHEMY_ECHO=True  # Enable query logging
```

---

## Deployment Checklist

- [ ] Set `DEBUG=False` in .env
- [ ] Use strong `SECRET_KEY` (minimum 32 characters)
- [ ] Configure proper `DATABASE_URL`
- [ ] Set `LOG_LEVEL=WARNING` or `ERROR`
- [ ] Update CORS settings for production domain
- [ ] Enable HTTPS/TLS termination
- [ ] Set up log aggregation
- [ ] Configure monitoring and alerts
- [ ] Test backup/restore procedures
- [ ] Set up automated security scans (Semgrep CI)
- [ ] Review and lock dependency versions
- [ ] Conduct security audit
- [ ] Performance test under load

---

## Quick Reference Commands

```bash
# Installation
poetry install
poetry run pip install semgrep

# Development
poetry run uvicorn app.main:app --reload
poetry run pytest
poetry run black app/
poetry run flake8 app/

# Docker
docker-compose up -d
docker-compose down
docker-compose logs -f api

# Database
poetry run alembic upgrade head
docker-compose exec postgres psql -U analyzer -d vulnerabilities

# Testing
poetry run pytest --cov=app
poetry run pytest app/tests/unit/ -v
poetry run pytest -k "test_sql_injection"

# Cleanup
docker-compose down -v
rm -rf __pycache__ .pytest_cache .coverage
```

---

## Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **SQLAlchemy Documentation**: https://docs.sqlalchemy.org/
- **Semgrep Documentation**: https://semgrep.dev/docs/
- **PostgreSQL Documentation**: https://www.postgresql.org/docs/
- **Docker Documentation**: https://docs.docker.com/
- **Poetry Documentation**: https://python-poetry.org/docs/

---

**Setup Guide Version**: 1.0  
**Last Updated**: October 27, 2024
