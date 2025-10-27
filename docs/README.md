# Vulnerability Analyzer - FastAPI Backend

A complete FastAPI-based Vulnerability Analysis Backend System that analyzes uploaded source code for security vulnerabilities (SQL Injection, XSS, CSRF) using Semgrep.

## Features

- 🔍 **Vulnerability Detection**: Analyze code for SQL Injection, XSS, CSRF, and other vulnerabilities
- 🚀 **FastAPI Framework**: Modern, fast web framework with automatic API documentation
- 🗄️ **PostgreSQL Integration**: Persistent storage with SQLAlchemy ORM
- 🐳 **Docker Support**: Complete Docker and Docker Compose setup
- ✅ **Comprehensive Testing**: Unit tests, integration tests with pytest
- 🔐 **JWT Authentication**: Security utilities for user authentication
- 📚 **API Documentation**: Auto-generated Swagger UI and ReDoc
- 🔄 **CI/CD Pipeline**: GitHub Actions workflow for testing and quality checks
- 🎨 **Code Quality**: Black, Flake8, pre-commit hooks configured

## Technical Stack

- **Language**: Python 3.10+
- **Framework**: FastAPI 0.104.1
- **Package Manager**: Poetry
- **Database**: PostgreSQL 15 with SQLAlchemy 2.0
- **Static Analysis**: Semgrep
- **Testing**: pytest with coverage
- **Containerization**: Docker & Docker Compose
- **Code Quality**: Black, Flake8, pre-commit
- **CI/CD**: GitHub Actions

## Project Structure

```
project_root/
├── app/
│   ├── main.py                 # FastAPI application factory
│   ├── api/
│   │   └── routes/
│   │       ├── analyze.py      # Analysis endpoints
│   │       └── results.py      # Results endpoints
│   ├── core/
│   │   ├── config.py           # Configuration management
│   │   ├── logging.py          # Logging setup
│   │   └── security.py         # JWT & password utilities
│   ├── db/
│   │   ├── base.py             # SQLAlchemy base
│   │   ├── models.py           # Database models
│   │   └── session.py          # Database session
│   ├── services/
│   │   └── vulnerability_detector.py  # Semgrep integration
│   ├── schemas/
│   │   ├── analysis.py         # Pydantic schemas
│   │   ├── user.py
│   │   └── vulnerability.py
│   └── tests/
│       ├── unit/               # Unit tests
│       ├── integration/        # Integration tests
│       └── conftest.py         # Pytest fixtures
├── docs/
│   ├── README.md               # Main documentation (you are here)
│   ├── QUICKSTART.md           # 5-minute setup
│   ├── SETUP_GUIDE.md          # Detailed setup
│   ├── ARCHITECTURE.md         # System design
│   ├── DEVELOPMENT.md          # Development guidelines
│   ├── PROJECT_SUMMARY.md      # Project overview
│   ├── DELIVERABLES.md         # File inventory
│   ├── COMPLETION_REPORT.md    # Completion report
│   └── INDEX.md                # Navigation guide
├── .env                        # Environment variables
├── docker-compose.yml          # Docker Compose config
├── Dockerfile                  # Docker image config
├── pyproject.toml             # Poetry configuration
├── .pre-commit-config.yaml    # Pre-commit hooks
├── .github/workflows/
│   └── tests.yml              # CI/CD pipeline
└── semgrep_rules/             # Semgrep rules
```

## Quick Start

### Prerequisites

- Python 3.10+
- Poetry
- Docker & Docker Compose (optional)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Bro-code-project
   ```

2. **Install dependencies with Poetry**
   ```bash
   poetry install
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

### Running Locally

#### Option 1: Using Docker Compose (Recommended)

```bash
# Start PostgreSQL and FastAPI
docker-compose up -d

# Run migrations (if using Alembic)
docker-compose exec api alembic upgrade head

# Access the API
open http://localhost:8000/docs
```

#### Option 2: Local Development

```bash
# Start PostgreSQL separately (or use Docker)
docker run -d \
  --name postgres \
  -e POSTGRES_USER=analyzer \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=vulnerabilities \
  -p 5432:5432 \
  postgres:15-alpine

# Run the FastAPI server
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# In another terminal, run tests
poetry run pytest
```

## API Endpoints

### Health Check
```http
GET /health
```

### Analyze Code
```http
POST /api/v1/analyze
Content-Type: application/json

{
  "code_content": "def query_user(user_id):\n    query = f\"SELECT * FROM users WHERE id = {user_id}\"\n    return db.execute(query)",
  "language": "python",
  "filename": "app.py"
}
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": 1,
  "filename": "app.py",
  "language": "python",
  "status": "completed",
  "created_at": "2024-10-27T10:30:00",
  "updated_at": "2024-10-27T10:30:05",
  "vulnerabilities": [
    {
      "id": 1,
      "vuln_type": "sql_injection",
      "severity": "high",
      "line_number": 2,
      "message": "SQL Injection via f-string formatting",
      "matched_code": "query = f\"SELECT * FROM users WHERE id = {user_id}\""
    }
  ]
}
```

### Get Analysis Results
```http
GET /api/v1/results/{analysis_id}
```

### Get Vulnerability Summary
```http
GET /api/v1/results/{analysis_id}/summary
```

**Response:**
```json
{
  "total": 3,
  "critical": 0,
  "high": 2,
  "medium": 1,
  "low": 0,
  "by_type": {
    "sql_injection": 2,
    "xss": 1
  }
}
```

## Testing

### Run All Tests
```bash
poetry run pytest
```

### Run Specific Test File
```bash
poetry run pytest app/tests/unit/test_vulnerability_detector.py -v
```

### Run with Coverage
```bash
poetry run pytest --cov=app --cov-report=html
```

### Run Integration Tests Only
```bash
poetry run pytest app/tests/integration/ -v
```

## Code Quality

### Format Code with Black
```bash
poetry run black app/
```

### Lint with Flake8
```bash
poetry run flake8 app/
```

### Set up Pre-commit Hooks
```bash
poetry run pre-commit install
poetry run pre-commit run --all-files
```

## Database Migrations

Using Alembic for migrations:

```bash
# Create a new migration
poetry run alembic revision --autogenerate -m "Add new table"

# Apply migrations
poetry run alembic upgrade head

# View migration history
poetry run alembic history
```

## Vulnerability Detection

The system detects three main vulnerability types:

### 1. SQL Injection
- F-string SQL queries: `f"SELECT * FROM users WHERE id = {user_id}"`
- String concatenation: `"SELECT * FROM users WHERE id = " + user_id`
- Dynamic query execution

### 2. XSS (Cross-Site Scripting)
- innerHTML assignments: `element.innerHTML = userInput`
- eval() usage: `eval(userCode)`
- document.write() calls

### 3. CSRF (Cross-Site Request Forgery)
- Missing CSRF token validation
- Unsafe form submissions

## Environment Variables

```env
# App
APP_NAME=Vulnerability Analyzer
DEBUG=True
API_V1_STR=/api/v1

# Database
DATABASE_URL=postgresql://analyzer:password@localhost:5432/vulnerabilities

# Security
SECRET_KEY=your-secret-key-minimum-32-characters
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Semgrep
SEMGREP_TIMEOUT=300

# Logging
LOG_LEVEL=INFO
```

## CI/CD Pipeline

GitHub Actions workflow runs on push/pull request:

1. **Linting**: Flake8 checks code quality
2. **Formatting**: Black checks code formatting
3. **Testing**: pytest runs unit and integration tests
4. **Security**: Semgrep security audit
5. **Coverage**: Reports test coverage to Codecov

View workflow at: `.github/workflows/tests.yml`

## Development Workflow

### 1. Create a Feature Branch
```bash
git checkout -b feature/my-feature
```

### 2. Make Changes and Test
```bash
poetry run pytest
poetry run black app/
poetry run flake8 app/
```

### 3. Commit and Push
```bash
git add .
git commit -m "Add my feature"
git push origin feature/my-feature
```

### 4. Create Pull Request
- GitHub Actions will automatically run tests
- Review and merge after CI passes

## Documentation

For more detailed information, see the documentation files in the `docs/` folder:

- **[QUICKSTART.md](QUICKSTART.md)** - Get started in 5 minutes
- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Detailed setup instructions
- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design
- **[DEVELOPMENT.md](DEVELOPMENT.md)** - Development guidelines
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Complete project overview
- **[DELIVERABLES.md](DELIVERABLES.md)** - List of all deliverables
- **[COMPLETION_REPORT.md](COMPLETION_REPORT.md)** - Project completion details
- **[INDEX.md](INDEX.md)** - Navigation guide for all documentation

## Troubleshooting

### PostgreSQL Connection Error
```bash
# Verify PostgreSQL is running
docker ps | grep postgres

# Check connection string in .env
DATABASE_URL=postgresql://analyzer:password@localhost:5432/vulnerabilities
```

### Port Already in Use
```bash
# Change port in docker-compose.yml or .env
# Or kill process using the port
lsof -ti:8000 | xargs kill -9
```

### Tests Failing
```bash
# Make sure database is running
# Run migrations
poetry run alembic upgrade head

# Clear test database
rm test.db

# Run tests with verbose output
poetry run pytest -vvs
```

## API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Performance Tips

1. **Enable query logging**: Set `SQLALCHEMY_ECHO=True` in development
2. **Use connection pooling**: Already configured in SQLAlchemy
3. **Cache results**: Implement Redis for frequently accessed analyses
4. **Async processing**: Use Celery for long-running Semgrep analyses

## Security Considerations

1. **Secrets Management**: Use environment variables for sensitive data
2. **Database**: Always use strong passwords in production
3. **CORS**: Configure CORS properly for production
4. **Rate Limiting**: Implement rate limiting on API endpoints
5. **Input Validation**: Pydantic schemas validate all inputs
6. **JWT**: Use strong secret keys (minimum 32 characters)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests
5. Run linting and formatting
6. Submit a pull request

## License

MIT License

## Contact

For questions or support, please open an issue on GitHub or refer to the documentation in the `docs/` folder.
