"""
IMPLEMENTATION GUIDE & QUICK START
===================================

This guide walks you through setting up and using the vulnerability detection system.
"""

# ============================================================================
# PART 1: INSTALLATION & SETUP
# ============================================================================

## Step 1: Install Python Dependencies

```bash
cd ~/llm_vuln_detector
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Expected output:
- Installing collected packages: torch, transformers, sentence-transformers, etc.
- Successfully installed all packages

## Step 2: Start Qdrant Vector Database

**Option A: Docker (Recommended)**
```bash
docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

**Option B: Standalone**
```bash
# Download from https://qdrant.tech/documentation/quick-start/
./qdrant --storage-path ./storage
```

Verify Qdrant is running:
```bash
curl http://localhost:6333/health
# Expected: {"status":"ok"}
```

## Step 3: Initialize Training Data

```bash
cd data
python dataset_loader.py      # Creates sample_dataset.csv
python init_qdrant.py         # Populates Qdrant with embeddings
```

Expected output:
```
Loaded 10 samples
Creating collection vulnerabilities...
Generating embeddings...
Uploading embeddings to Qdrant...
Collection info: {...}
Initialization completed successfully!
```

## Step 4: Start the API Server

```bash
cd api
python main.py
```

Expected output:
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Visit: http://localhost:8000/docs (Swagger UI)

---

# ============================================================================
# PART 2: BASIC USAGE
# ============================================================================

## Test 1: Health Check

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "services": {
    "embedding": "ready",
    "qdrant": "ready",
    "llm": "ready",
    "knowledge_graph": "ready"
  }
}
```

## Test 2: Analyze Vulnerable Code

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "code": "query = \"SELECT * FROM users WHERE id = \" + str(user_id)"
  }'
```

Response:
```json
{
  "code_snippet": "query = \"SELECT * FROM users WHERE id = \" + str(user_id)",
  "label": "malicious",
  "confidence": 0.87,
  "confidence_level": "HIGH",
  "vulnerability_type": "sql_injection",
  "explanation": "...",
  "fix_suggestion": "...",
  "risk_level": "HIGH",
  "similar_examples": [...],
  "related_vulnerabilities": [...],
  "mitigations": [...]
}
```

## Test 3: Python Client Example

```python
import requests

# Initialize
BASE_URL = "http://localhost:8000"

# Analyze code
vulnerable_code = """
user_id = request.args['id']
query = f"SELECT * FROM users WHERE id = {user_id}"
result = db.execute(query)
"""

response = requests.post(
    f"{BASE_URL}/analyze",
    json={"code": vulnerable_code}
)

result = response.json()
print(f"Verdict: {result['label']}")
print(f"Confidence: {result['confidence']:.0%}")
print(f"Type: {result['vulnerability_type']}")
print(f"Fix: {result['fix_suggestion']}")
```

---

# ============================================================================
# PART 3: WORKFLOW EXAMPLES
# ============================================================================

## Workflow 1: Batch Code Review

```python
import requests

codes_to_review = [
    # SQL Injection
    "query = 'SELECT * FROM users WHERE email = ' + user_email",
    
    # XSS
    "response.write(f'<h1>Hello {user_name}</h1>')",
    
    # Path Traversal
    "file_path = '/uploads/' + request.args['file']",
    
    # Safe Code
    "query = db.execute('SELECT * FROM users WHERE id = ?', [user_id])",
]

# Batch analyze
response = requests.post(
    "http://localhost:8000/batch_analyze",
    json={"codes": codes_to_review}
)

results = response.json()
for i, analysis in enumerate(results['analyses'], 1):
    status = "⚠️ VULNERABLE" if analysis['label'] == 'malicious' else "✅ SAFE"
    print(f"Code {i}: {status} ({analysis['vulnerability_type']})")
    print(f"  Confidence: {analysis['confidence']:.0%}")
    print(f"  Risk: {analysis['risk_level']}")
    print()
```

## Workflow 2: Vulnerability Deep Dive

```python
import requests

# Get detailed info about SQL injection
response = requests.get(
    "http://localhost:8000/knowledge_graph/vulnerabilities/sql_injection"
)

info = response.json()

print("SQL Injection Analysis")
print("=" * 50)

print("\n📌 Similar Vulnerabilities:")
for vuln in info['similar']:
    print(f"  - {vuln['vulnerability']} (distance: {vuln['distance']})")

print("\n🛡️ Mitigations:")
for mitigation in info['fixes']:
    print(f"  - {mitigation['fix']}")

print("\n⚔️ Attack Patterns:")
for pattern in info['attack_patterns']:
    print(f"  - {pattern['pattern']}")
```

## Workflow 3: Monitor Continuous Learning

```python
import requests
import time

# Monitor retraining over time
for i in range(5):
    response = requests.get("http://localhost:8000/retraining/status")
    status = response.json()
    
    print(f"Check {i+1}:")
    print(f"  Pending samples: {status['pending_samples']}/{status['threshold']}")
    print(f"  Ready: {status['ready']}")
    
    if status['ready']:
        # Trigger retraining
        response = requests.post("http://localhost:8000/retraining/trigger")
        print(f"  Action: Retraining triggered")
    
    time.sleep(10)

# View retraining history
response = requests.get("http://localhost:8000/retraining/logs")
logs = response.json()
print(f"\nTotal retraining events: {logs['total_events']}")
for log in logs['logs'][-3:]:
    print(f"  - {log['timestamp']}: {log['status']} ({log['samples_used']} samples)")
```

---

# ============================================================================
# PART 4: COMMON SCENARIOS
# ============================================================================

## Scenario 1: Code Review Before Deployment

```python
import requests
from pathlib import Path

def review_code_files(directory):
    """Review all Python files in a directory"""
    
    vulnerabilities_found = []
    
    for py_file in Path(directory).glob("**/*.py"):
        with open(py_file, 'r') as f:
            code = f.read()
        
        # Analyze file
        response = requests.post(
            "http://localhost:8000/analyze",
            json={"code": code}
        )
        
        result = response.json()
        
        if result['label'] == 'malicious' and result['confidence'] > 0.7:
            vulnerabilities_found.append({
                'file': str(py_file),
                'type': result['vulnerability_type'],
                'confidence': result['confidence'],
                'fix': result['fix_suggestion']
            })
    
    return vulnerabilities_found

# Usage
issues = review_code_files("./src")
for issue in issues:
    print(f"❌ {issue['file']}")
    print(f"   Type: {issue['type']}")
    print(f"   Fix: {issue['fix']}")
```

## Scenario 2: Build Pipeline Integration

```python
# CI/CD Pipeline Integration
import subprocess
import requests
import json

def scan_code_for_ci():
    """Scan code as part of CI pipeline"""
    
    # Get modified files from git
    result = subprocess.run(
        ["git", "diff", "--name-only", "HEAD~1"],
        capture_output=True, text=True
    )
    modified_files = result.stdout.strip().split('\n')
    
    # Analyze each file
    failed_checks = 0
    for file in modified_files:
        if not file.endswith('.py'):
            continue
        
        with open(file, 'r') as f:
            code = f.read()
        
        response = requests.post(
            "http://localhost:8000/analyze",
            json={"code": code}
        )
        
        result = response.json()
        
        if result['confidence'] > 0.8 and result['label'] == 'malicious':
            print(f"FAIL: {file} - {result['vulnerability_type']}")
            failed_checks += 1
    
    # Exit with error if vulnerabilities found
    if failed_checks > 0:
        exit(1)
```

## Scenario 3: Training Data Collection

```python
import requests
import csv
from datetime import datetime

# Collect predictions for future retraining
predictions_log = []

def analyze_and_log(code, expected_type=None):
    """Analyze code and log for retraining"""
    
    response = requests.post(
        "http://localhost:8000/analyze",
        json={"code": code}
    )
    
    result = response.json()
    
    # Log for retraining
    predictions_log.append({
        "timestamp": datetime.now().isoformat(),
        "code": code,
        "predicted_type": result['vulnerability_type'],
        "predicted_label": result['label'],
        "confidence": result['confidence'],
        "expected_type": expected_type,
        "correct": result['vulnerability_type'] == expected_type if expected_type else None
    })
    
    return result

# Collect training data from real-world examples
test_cases = [
    ("user_id = request.args['id']\\nquery = f'SELECT * FROM users WHERE id = {user_id}'", "sql_injection"),
    ("return f'<h1>Welcome {user_input}</h1>'", "xss"),
    # ... more test cases
]

for code, expected_type in test_cases:
    result = analyze_and_log(code, expected_type)
    print(f"✓ Logged: {expected_type} (confidence: {result['confidence']:.2f})")

# Save logs
with open('predictions_log.csv', 'w') as f:
    writer = csv.DictWriter(f, fieldnames=predictions_log[0].keys())
    writer.writeheader()
    writer.writerows(predictions_log)

print(f"Saved {len(predictions_log)} predictions to predictions_log.csv")
```

---

# ============================================================================
# PART 5: CUSTOMIZATION
# ============================================================================

## Customize Vulnerability Types

Edit `config/settings.py`:

```python
VULNERABILITY_TYPES = [
    "sql_injection",
    "xss",
    "csrf",
    # Add your custom types
    "custom_vulnerability",
]

PROMPTS = {
    "custom_vulnerability": {
        "explain": "Analyze for custom vulnerability pattern:\n{code}",
        "fix": "Suggest fix for custom vulnerability:\n{code}",
        "risk": "Rate risk for custom vulnerability:\n{code}"
    },
    # ... existing prompts
}
```

## Change LLM Model

```python
# In config/settings.py
LLM_MODEL = "microsoft/phi-2"  # Or other model

# Options:
# - TinyLlama/TinyLlama-1.1B-Chat-v1.0  (recommended, small)
# - microsoft/phi-2                      (better quality)
# - mistralai/Mistral-7B-v0.1           (larger)
```

## Adjust Confidence Thresholds

```python
# In config/settings.py
CONFIDENCE_THRESHOLD_HIGH = 0.75
CONFIDENCE_THRESHOLD_MEDIUM = 0.50

# Components' weights in confidence calculation
# See services/confidence_scorer.py calculate_final_confidence()
```

## Fine-tune on Custom Dataset

```python
from retrain.retrain_manager import RetrainingManager
from services.embedding_service import EmbeddingService
from services.qdrant_service import QdrantService
from retrain.knowledge_graph import KnowledgeGraph

# Initialize services
emb_service = EmbeddingService()
qd_service = QdrantService()
kg = KnowledgeGraph()
kg.initialize_vulnerability_graph()

# Create retraining manager
manager = RetrainingManager(emb_service, qd_service, kg)

# Import your labeled data
manager.import_labeled_data("my_training_data.csv")

# CSV format should have columns:
# code, vulnerability_type, label, confidence, explanation

# Trigger retraining
manager.trigger_retraining()

# Check status
status = manager.get_retraining_status()
print(status)
```

---

# ============================================================================
# PART 6: TROUBLESHOOTING
# ============================================================================

## Issue: "Connection refused" to Qdrant

```bash
# Check if Qdrant is running
curl http://localhost:6333/health

# If not running, start it:
docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant
```

## Issue: Out of Memory

```python
# Reduce batch size in config/settings.py
RETRAIN_BATCH_SIZE = 8  # Instead of 32

# Use CPU instead of GPU
# In services/llm_service.py:
self.device = "cpu"

# Or use TinyLlama instead of larger models
LLM_MODEL = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
```

## Issue: Slow Model Downloads

```bash
# Pre-download models to cache
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
python -c "from transformers import AutoModel; AutoModel.from_pretrained('TinyLlama/TinyLlama-1.1B-Chat-v1.0')"
```

## Issue: Collection Not Found in Qdrant

```bash
# Initialize collection
curl -X POST http://localhost:8000/qdrant/initialize

# Or manually:
cd data
python init_qdrant.py
```

---

# ============================================================================
# PART 7: NEXT STEPS
# ============================================================================

1. **Explore the Code**
   - Read through `api/main.py` to understand the API
   - Check `services/` for component implementations
   - Review `config/settings.py` for customization options

2. **Expand Training Data**
   - Add more labeled examples to `data/payload_dataset.csv`
   - Trigger retraining to improve accuracy
   - Use real-world code samples from your codebase

3. **Integrate with Your Tools**
   - Add to pre-commit hooks
   - Integrate with GitHub Actions
   - Build custom dashboard for monitoring

4. **Performance Optimization**
   - Profile the system with your code samples
   - Optimize vector search parameters
   - Consider model quantization for faster inference

5. **Production Deployment**
   - Containerize with Docker
   - Set up monitoring and logging
   - Implement result caching
   - Add authentication to API

---

# ============================================================================
# PART 8: API REFERENCE QUICK START
# ============================================================================

### Analyze Code
```
POST /analyze
Content-Type: application/json

{
  "code": "vulnerable code here",
  "vulnerability_type": "optional_type"
}

Response: VulnerabilityAnalysis with analysis results
```

### Batch Analyze
```
POST /batch_analyze
{
  "codes": ["code1", "code2", ...],
  "vulnerability_type": "optional_type"
}

Response: {"analyses": [...], "count": N}
```

### Get Retraining Status
```
GET /retraining/status

Response: {
  "pending_samples": N,
  "threshold": 10,
  "ready": boolean,
  "last_event": {...}
}
```

### View Knowledge Graph
```
GET /knowledge_graph/vulnerabilities/{vuln_type}

Response: {
  "vulnerability_type": "...",
  "similar": [...],
  "fixes": [...],
  "attack_patterns": [...]
}
```

### Full API Docs
```
Visit: http://localhost:8000/docs
```

---

Happy Analyzing! 🛡️
