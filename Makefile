.PHONY: help install dev test lint format clean docker-up docker-down

help:
	@echo "Vulnerability Analyzer - Development Commands"
	@echo ""
	@echo "Installation:"
	@echo "  make install          Install dependencies with Poetry"
	@echo "  make install-semgrep  Install Semgrep"
	@echo ""
	@echo "Development:"
	@echo "  make dev              Start development server (with reload)"
	@echo "  make shell            Open Python interactive shell"
	@echo ""
	@echo "Testing:"
	@echo "  make test             Run all tests with coverage"
	@echo "  make test-unit        Run unit tests only"
	@echo "  make test-integration Run integration tests only"
	@echo "  make test-fast        Run tests without coverage"
	@echo "  make test-watch       Run tests in watch mode"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint             Run Flake8 linting"
	@echo "  make format           Format code with Black"
	@echo "  make format-check     Check formatting without changes"
	@echo "  make sort-imports     Sort imports with isort"
	@echo "  make quality          Run all quality checks"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build     Build Docker image"
	@echo "  make docker-up        Start Docker Compose services"
	@echo "  make docker-down      Stop Docker Compose services"
	@echo "  make docker-logs      View Docker logs"
	@echo "  make docker-clean     Remove Docker volumes and containers"
	@echo ""
	@echo "Database:"
	@echo "  make db-init          Initialize database"
	@echo "  make db-migrate       Run migrations"
	@echo "  make db-reset         Reset database (careful!)"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean            Clean Python cache and test artifacts"
	@echo "  make freeze           Show dependency tree"
	@echo ""

# Installation
install:
	poetry install

install-semgrep:
	poetry run pip install semgrep

# Development
dev:
	poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

shell:
	poetry run python

# Testing
test:
	poetry run pytest --cov=app --cov-report=html --cov-report=term

test-unit:
	poetry run pytest app/tests/unit/ -v

test-integration:
	poetry run pytest app/tests/integration/ -v

test-fast:
	poetry run pytest --tb=short

test-watch:
	poetry run pytest-watch app/tests/ -- --cov=app

test-specific:
	poetry run pytest $(TEST_PATH) -v

# Code Quality
lint:
	poetry run flake8 app/ --statistics

format:
	poetry run black app/

format-check:
	poetry run black app/ --check --diff

sort-imports:
	poetry run isort app/

quality: format lint sort-imports
	@echo "✓ All quality checks passed!"

# Docker
docker-build:
	docker-compose build

docker-up:
	docker-compose up -d
	@echo "✓ Services started"
	@echo "  API: http://localhost:8000"
	@echo "  Docs: http://localhost:8000/docs"
	@echo "  Database: localhost:5432"

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f api

docker-clean:
	docker-compose down -v
	@echo "✓ Containers and volumes removed"

# Database
db-init:
	poetry run python -c "from app.db.base import Base; from app.db.session import engine; Base.metadata.create_all(bind=engine)"
	@echo "✓ Database initialized"

db-migrate:
	poetry run alembic upgrade head
	@echo "✓ Migrations applied"

db-reset:
	@echo "⚠ Warning: This will delete all data!"
	@echo "Press Ctrl+C to cancel, or wait 3 seconds to continue..."
	@sleep 3
	docker-compose exec postgres psql -U analyzer vulnerabilities -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
	@echo "✓ Database reset"

# Utilities
clean:
	find . -type d -name __pycache__ -exec rm -r {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -r {} +
	find . -type d -name ".coverage" -exec rm -r {} +
	find . -type d -name "htmlcov" -exec rm -r {} +
	find . -type f -name ".DS_Store" -delete
	@echo "✓ Cleaned up"

freeze:
	poetry show --tree

lock-update:
	poetry lock --no-update

# Combined commands
setup: install db-init
	@echo "✓ Setup complete!"
	@echo "Start development with: make dev"

full-test: format lint test
	@echo "✓ All checks passed!"

pre-commit: format lint sort-imports test
	@echo "✓ Ready to commit!"
