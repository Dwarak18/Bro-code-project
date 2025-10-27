"""Development and Testing Guidelines"""

# Development Guidelines

## Code Style

### Black Formatting
- Line length: 100 characters
- Python 3.10 target version
- Run before committing: `poetry run black app/`

### Flake8 Linting
- Max line length: 100
- Ignore E203, W503 (compatibility with Black)
- Run: `poetry run flake8 app/`

### Import Sorting
- Use isort for consistent import ordering
- Compatible with Black
- Run: `poetry run isort app/`

## Testing Requirements

### Test Coverage
- Minimum coverage: 80%
- All new features require tests
- Unit tests for services
- Integration tests for API endpoints

### Running Tests

```bash
# All tests with coverage
poetry run pytest --cov=app --cov-report=html

# Specific test suite
poetry run pytest app/tests/unit/ -v
poetry run pytest app/tests/integration/ -v

# Single test
poetry run pytest app/tests/unit/test_vulnerability_detector.py::TestVulnerabilityDetector::test_sql_injection_detection -v

# Watch mode
poetry run pytest-watch app/tests/ -- --cov=app
```

## Git Workflow

### Branch Naming
- Feature: `feature/description`
- Fix: `fix/description`
- Docs: `docs/description`

### Commit Messages
```
type(scope): brief description

- Detailed explanation if needed
- Point form for multiple changes

type: feat, fix, docs, style, refactor, test, chore
scope: api, db, security, services, etc.
```

### Pull Request Checklist
- [ ] Tests pass locally
- [ ] Code formatted with Black
- [ ] Linting passes (Flake8)
- [ ] Test coverage maintained/improved
- [ ] Documentation updated
- [ ] Pre-commit hooks pass

## Adding New Features

### 1. SQL Injection Detection

```python
# app/services/vulnerability_detector.py

class VulnerabilityDetector:
    def _classify_vulnerability(self, rule_id: str, message: str) -> tuple:
        # Add new detection logic here
        if "my-new-pattern" in rule_id:
            return "my_vuln_type", "severity"
```

### 2. New API Endpoint

```python
# app/api/routes/new_feature.py

from fastapi import APIRouter

router = APIRouter(prefix="/new-feature", tags=["feature"])

@router.post("", response_model=ResponseSchema)
def create_feature(request: RequestSchema):
    """Docstring for automatic Swagger documentation"""
    return {...}
```

Then add to `app/main.py`:
```python
from app.api.routes import new_feature
app.include_router(new_feature.router, prefix=settings.api_v1_str)
```

### 3. New Database Model

```python
# app/db/models.py

class NewModel(Base):
    __tablename__ = "new_models"
    
    id = Column(Integer, primary_key=True)
    # Add columns

# Create migration:
poetry run alembic revision --autogenerate -m "Add new_models table"
poetry run alembic upgrade head
```

### 4. New Test

```python
# app/tests/unit/test_new_feature.py

import pytest

class TestNewFeature:
    def test_something(self):
        # Arrange
        input_data = ...
        
        # Act
        result = function_under_test(input_data)
        
        # Assert
        assert result == expected
```

## Common Development Tasks

### Add New Dependency
```bash
poetry add package-name
poetry lock
```

### Update Dependencies
```bash
poetry update
poetry lock
```

### Generate Database Migration
```bash
poetry run alembic revision --autogenerate -m "Description"
poetry run alembic upgrade head
```

### Check Imports
```bash
poetry run isort app/ --check-only --diff
poetry run isort app/  # Fix automatically
```

### Run All Quality Checks
```bash
poetry run black app/ --check
poetry run flake8 app/
poetry run isort app/ --check-only
poetry run pytest --cov=app
```

## Debugging

### Print Debug Info
```python
from app.core.logging import get_logger

logger = get_logger(__name__)
logger.debug(f"Variable value: {var}")
logger.info("Something happened")
logger.warning("Something might be wrong")
logger.error("Something is wrong")
```

### Database Query Debug
```env
# In .env or when running
SQLALCHEMY_ECHO=True
```

### Python Debugger
```python
import pdb; pdb.set_trace()  # Pause execution here
```

### FastAPI Debug Mode
```env
DEBUG=True
```

## Performance Testing

### Load Testing with Apache Bench
```bash
# Single request
ab -n 100 -c 10 http://localhost:8000/health

# POST request
ab -n 100 -c 10 -T application/json \
  -p payload.json http://localhost:8000/api/v1/analyze
```

### Profiling
```python
from cProfile import Profile
from pstats import Stats

profiler = Profile()
profiler.enable()

# Code to profile
function_to_profile()

profiler.disable()
stats = Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats()
```

---

**Development Guidelines Version**: 1.0  
**Last Updated**: October 27, 2024
