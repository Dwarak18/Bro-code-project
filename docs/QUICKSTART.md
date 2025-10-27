# QUICKSTART.md - Get Started in 5 Minutes

## ⚡ Quick Start (Fastest Way)

### Prerequisites
- Docker & Docker Compose installed
- 5 minutes of your time

### Step 1: Clone and Start

```bash
git clone <repository-url>
cd Bro-code-project
docker-compose up -d
```

### Step 2: Verify It Works

```bash
# Wait 10 seconds for services to start
sleep 10

# Health check
curl http://localhost:8000/health

# Should return:
# {"status":"healthy","version":"0.1.0"}
```

### Step 3: Test the API

```bash
# Analyze vulnerable Python code
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "code_content": "query = f\"SELECT * FROM users WHERE id = {user_id}\"",
    "language": "python"
  }'
```

### Step 4: View Results

```bash
# Copy the "id" from the response above, then:
ANALYSIS_ID="<paste-id-here>"

# Get detailed results
curl http://localhost:8000/api/v1/results/$ANALYSIS_ID

# Get summary
curl http://localhost:8000/api/v1/results/$ANALYSIS_ID/summary
```

### Step 5: View Interactive Docs

Open in browser:
```
http://localhost:8000/docs
```

---

## 📊 What Just Happened?

1. **Started PostgreSQL** - Database container (port 5432)
2. **Started FastAPI** - API server (port 8000)
3. **Analyzed Code** - Detected SQL Injection vulnerability
4. **Stored Results** - In PostgreSQL database
5. **Retrieved Results** - Via REST API

---

## 📚 Common Next Steps

### View API Documentation
```
Open: http://localhost:8000/docs
```

### Analyze Different Code Types

**JavaScript with XSS:**
```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "code_content": "element.innerHTML = userInput",
    "language": "javascript"
  }'
```

**Python with eval():**
```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "code_content": "result = eval(user_code)",
    "language": "python"
  }'
```

### Access Database

```bash
# Connect to PostgreSQL
docker-compose exec postgres psql -U analyzer -d vulnerabilities

# Inside psql:
\dt                          # List tables
SELECT * FROM analyses;      # View analyses
SELECT * FROM vulnerabilities;  # View vulnerabilities
\q                           # Exit
```

### View Logs

```bash
# API logs
docker-compose logs -f api

# Database logs
docker-compose logs -f postgres

# Stop following logs: Ctrl+C
```

---

## 🛑 Stop Services

```bash
# Stop but keep data
docker-compose stop

# Stop and remove (deletes database)
docker-compose down

# Stop and clean everything
docker-compose down -v
```

---

## 🔧 Local Development (Without Docker)

### Prerequisites
- Python 3.10+
- Poetry
- PostgreSQL

### Setup

```bash
# 1. Install dependencies
poetry install

# 2. Start PostgreSQL (separate terminal)
docker run -d -p 5432:5432 \
  -e POSTGRES_USER=analyzer \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=vulnerabilities \
  postgres:15-alpine

# 3. Initialize database
poetry run python -c "from app.db.base import Base; from app.db.session import engine; Base.metadata.create_all(bind=engine)"

# 4. Start API server
poetry run uvicorn app.main:app --reload

# 5. In new terminal, test
curl http://localhost:8000/health
```

---

## 🧪 Running Tests

```bash
# All tests
poetry run pytest --cov=app

# Just unit tests
poetry run pytest app/tests/unit/ -v

# Just integration tests
poetry run pytest app/tests/integration/ -v

# Watch mode (re-run on file changes)
poetry run pytest-watch app/tests/
```

---

## 💡 Tips & Tricks

### Using Postman

1. Import `Postman_Collection.json` into Postman
2. Set variable: `base_url` = `http://localhost:8000`
3. Try requests from the collection

### Code Formatting

```bash
# Format all code
poetry run black app/

# Check without changing
poetry run black app/ --check

# Lint code
poetry run flake8 app/
```

### Watch Logs in Real-Time

```bash
docker-compose logs -f api --tail=50
```

### Inspect Database Queries

```env
# Add to .env
SQLALCHEMY_ECHO=True
```

Then run server and watch SQL queries in logs.

---

## 📖 Learn More

- **Full Setup Guide**: See `SETUP_GUIDE.md`
- **Architecture**: See `ARCHITECTURE.md`
- **Development**: See `DEVELOPMENT.md`
- **API Docs**: http://localhost:8000/docs (when running)

---

## ❓ Troubleshooting

### Port 8000 in use
```bash
# Find and kill process
lsof -ti:8000 | xargs kill -9

# Or use different port
docker-compose run -p 8001:8000 api
```

### PostgreSQL won't start
```bash
# Check logs
docker-compose logs postgres

# Clean up and restart
docker-compose down -v
docker-compose up
```

### Tests failing
```bash
# Make sure DB is running
docker-compose up -d postgres

# Clean test cache
rm -rf .pytest_cache test.db

# Run tests
poetry run pytest -vvs
```

---

## 🎯 Full Feature Demo

```bash
# 1. Start system
docker-compose up -d

# 2. Analyze vulnerable code
RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{"code_content": "query = f\"SELECT * FROM users WHERE id = {id}\"", "language": "python"}')

# 3. Extract analysis ID
ANALYSIS_ID=$(echo $RESPONSE | grep -o '"id":"[^"]*' | head -1 | cut -d'"' -f4)

# 4. Get results
curl -s http://localhost:8000/api/v1/results/$ANALYSIS_ID | jq .

# 5. Get summary
curl -s http://localhost:8000/api/v1/results/$ANALYSIS_ID/summary | jq .

# 6. View in docs
echo "Open: http://localhost:8000/docs"
```

---

**You're all set! 🎉**

The API is now running and ready to analyze code for vulnerabilities.
Start with http://localhost:8000/docs for interactive documentation.

---

**Quick Start Version**: 1.0  
**Last Updated**: October 27, 2024
