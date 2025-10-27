# Local AI Vulnerability Detection System

A fully local, lightweight AI system that analyzes code for security vulnerabilities using **Retrieval-Augmented Generation (RAG)**, **knowledge graphs**, and **dynamic confidence scoring**.

## 🎯 Features

✅ **100% Local Execution** - No cloud APIs, no external dependencies  
✅ **Fast Embedding-Based Retrieval** - Qdrant vector database for semantic search  
✅ **Local LLM Reasoning** - TinyLlama or Phi-2 for code analysis  
✅ **Knowledge Graph** - NetworkX-based vulnerability relationship mapping  
✅ **Dynamic Confidence Scoring** - Multi-component confidence calculation  
✅ **Self-Retraining Pipeline** - Continuous model improvement  
✅ **REST API** - FastAPI backend for easy integration  
✅ **Comprehensive Analysis** - Explanations, fix suggestions, risk levels, and mitigations  

## 🏗️ Architecture

### Core Components

```
Code Input
    ↓
[Embedding Service] → SentenceTransformer (all-MiniLM-L6-v2)
    ↓
[Vector Search] → Qdrant (semantic retrieval)
    ↓
[Retrieved Context] → Knowledge Graph + Similar Examples
    ↓
[LLM Analysis] → TinyLlama (local inference)
    ↓
[Confidence Scoring] → Multi-component calculation
    ↓
[Output] → JSON with verdict, confidence, explanation, fixes
    ↓
[Logging & Retraining] → Update knowledge graph & embeddings
```

### Project Structure

```
llm_vuln_detector/
├── config/
│   └── settings.py              # Configuration and prompt templates
├── services/
│   ├── embedding_service.py     # SentenceTransformer embeddings
│   ├── qdrant_service.py        # Vector database operations
│   ├── llm_service.py           # Local LLM inference
│   └── confidence_scorer.py     # Confidence calculation engine
├── retrain/
│   ├── knowledge_graph.py       # NetworkX knowledge graph
│   └── retrain_manager.py       # Retraining pipeline
├── api/
│   └── main.py                  # FastAPI server
├── data/
│   ├── dataset_loader.py        # Dataset utilities
│   ├── init_qdrant.py          # Qdrant initialization
│   └── payload_dataset.csv      # Sample training data
├── tests/
│   ├── test_services.py         # Unit tests
│   └── test_api.py             # API integration tests
├── requirements.txt             # Python dependencies
└── README.md
```

## 📋 Prerequisites

- **Python 3.9+**
- **RAM**: 8GB+ (for running local LLM)
- **Storage**: 10GB+ (for models)
- **Docker** (for Qdrant vector database)

## 🚀 Installation & Setup

### 1. Clone and Setup

```bash
cd ~/llm_vuln_detector
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Start Qdrant Vector Database

```bash
# Using Docker (recommended)
docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant

# Or download standalone: https://qdrant.tech/documentation/quick-start/
```

### 3. Initialize Training Data

```bash
cd data
python dataset_loader.py      # Create sample dataset
python init_qdrant.py         # Populate Qdrant with embeddings
```

### 4. Start the API Server

```bash
cd api
python main.py
```

The API will be available at: `http://localhost:8000`

View API documentation: `http://localhost:8000/docs`

## 🎯 Usage

### Quick Start - Analyze Code

```python
import requests

# Analyze a code snippet
payload = {
    "code": "query = 'SELECT * FROM users WHERE id = ' + str(user_id)"
}

response = requests.post("http://localhost:8000/analyze", json=payload)
result = response.json()

print(f"Label: {result['label']}")
print(f"Confidence: {result['confidence']:.2f}")
print(f"Vulnerability Type: {result['vulnerability_type']}")
print(f"Explanation: {result['explanation']}")
print(f"Fix Suggestion: {result['fix_suggestion']}")
```

### Example Response

```json
{
  "code_snippet": "query = 'SELECT * FROM users WHERE id = ' + str(user_id)",
  "label": "malicious",
  "confidence": 0.87,
  "confidence_level": "HIGH",
  "vulnerability_type": "sql_injection",
  "explanation": "This code is vulnerable to SQL injection because user input is directly concatenated into the SQL query without sanitization.",
  "fix_suggestion": "Use parameterized queries or prepared statements instead.",
  "risk_level": "HIGH",
  "similar_examples": [...],
  "related_vulnerabilities": [...],
  "mitigations": [
    {
      "fix": "parameterized_queries",
      "relation": "mitigated_by",
      "weight": 1.0
    }
  ]
}
```

### Batch Analysis

```python
# Analyze multiple code snippets
payload = {
  "codes": [
    "code_snippet_1",
    "code_snippet_2",
    "code_snippet_3"
  ]
}

response = requests.post("http://localhost:8000/batch_analyze", json=payload)
```

### Monitor Retraining

```python
# Get retraining status
response = requests.get("http://localhost:8000/retraining/status")
status = response.json()

print(f"Pending samples: {status['pending_samples']}")
print(f"Ready for retraining: {status['ready']}")

# Manually trigger retraining
response = requests.post("http://localhost:8000/retraining/trigger")
```

### Explore Knowledge Graph

```python
# Get vulnerability information
response = requests.get("http://localhost:8000/knowledge_graph/vulnerabilities/sql_injection")
info = response.json()

print(f"Similar vulnerabilities: {info['similar']}")
print(f"Mitigations: {info['fixes']}")
print(f"Attack patterns: {info['attack_patterns']}")

# Get graph statistics
response = requests.get("http://localhost:8000/knowledge_graph/stats")
stats = response.json()
print(f"Vulnerability types: {stats['num_nodes']}")
print(f"Relationships: {stats['num_edges']}")
```

## 🧠 Models

### Embedding Model
- **all-MiniLM-L6-v2** (SentenceTransformer)
- Size: ~22 MB
- Dimension: 384
- Inference: ~100ms for code snippet

### LLM Model
- **TinyLlama-1.1B-Chat-v1.0** (recommended for low-resource)
  - Size: ~2.5 GB
  - Inference: ~500ms per request
  
- **microsoft/phi-2** (better quality, higher resource)
  - Size: ~5.5 GB
  - Inference: ~1000ms per request

**To use Phi-2 instead of TinyLlama:**
```python
# In config/settings.py
LLM_MODEL = "microsoft/phi-2"
```

## 🔬 Confidence Scoring

The system uses a **multi-component confidence calculation**:

1. **Similarity Confidence** (40% weight)
   - Based on cosine similarity to retrieved examples
   - Range: 0.0 - 1.0

2. **Retrieval Confidence** (35% weight)
   - Based on quality of vector search results
   - Range: 0.0 - 1.0

3. **Consistency Confidence** (25% weight)
   - Based on consistency with past predictions
   - Range: 0.0 - 1.0

**Final Confidence = 0.4 × Similarity + 0.35 × Retrieval + 0.25 × Consistency**

### Confidence Levels

- **HIGH**: ≥ 0.75 (High confidence in verdict)
- **MEDIUM**: 0.50 - 0.74 (Moderate confidence)
- **LOW**: < 0.50 (Low confidence, manual review recommended)

## 🔄 Retraining Pipeline

### How It Works

1. **Sample Collection**: Predictions are logged with confidence scores
2. **Trigger Threshold**: When 10+ high-confidence predictions accumulate
3. **Retraining**:
   - Re-embed new samples using updated embeddings
   - Upload to Qdrant
   - Fine-tune embedding model
   - Update knowledge graph statistics

### Configuration

```python
# In config/settings.py
RETRAIN_TRIGGER_THRESHOLD = 10     # Samples needed to trigger
RETRAIN_BATCH_SIZE = 32            # Batch size for fine-tuning
RETRAIN_EPOCHS = 1                 # Training epochs
```

### Manual Retraining

```python
# Import labeled data
from retrain.retrain_manager import RetrainingManager

manager = RetrainingManager(embedding_service, qdrant_service, knowledge_graph)
manager.import_labeled_data("new_training_data.csv")
manager.trigger_retraining()
```

## 📊 Knowledge Graph

The knowledge graph captures vulnerability relationships:

```
SQL_Injection ─[similar_to]─→ LDAP_Injection
     ↓
   [mitigated_by]
     ↓
Parameterized_Queries

XSS ─[similar_to]─→ HTML_Injection
 ↓
[mitigated_by]
 ↓
Input_Sanitization
```

### Relationship Types

- **similar_to**: Vulnerabilities with similar exploitation methods
- **mitigated_by**: Fixes or preventative measures
- **prevented_by**: Defensive techniques
- **exploited_by**: Attack patterns that leverage this vulnerability

### Export/Import

```python
from retrain.knowledge_graph import KnowledgeGraph

kg = KnowledgeGraph()
kg.initialize_vulnerability_graph()

# Export
kg.export_to_json("knowledge_graph.json")

# Import
kg.import_from_json("knowledge_graph.json")
```

## 🧪 Testing

### Run Unit Tests

```bash
cd tests
pytest test_services.py -v
```

### Run API Integration Tests

```bash
pytest test_api.py -v
```

### Test Coverage

- Embedding service (generation, batching)
- Confidence scoring (multi-component, classification)
- Knowledge graph (relationships, traversal, statistics)
- API endpoints (analysis, retraining, knowledge graph)

## 📈 Performance Metrics

### Typical Performance (on M1 Mac / 8GB RAM)

| Operation | Latency | Notes |
|-----------|---------|-------|
| Single embedding | ~100ms | SentenceTransformer |
| Batch embeddings (10) | ~200ms | With batching |
| Vector search | ~50ms | Qdrant |
| LLM inference | ~500ms-1s | TinyLlama |
| Full analysis | ~1.5-2s | Complete pipeline |
| Retraining (10 samples) | ~30s | Fine-tuning + upload |

### Optimization Tips

1. **Batch Processing**: Analyze multiple codes together
2. **Caching**: Results cached for identical code
3. **Model Quantization**: Use 4-bit quantization for LLM
4. **Vector Indexing**: Qdrant automatically optimizes search

## 🛡️ Supported Vulnerability Types

1. **SQL Injection** - Unsanitized database queries
2. **Cross-Site Scripting (XSS)** - Unescaped user input in HTML
3. **CSRF** - Missing CSRF token validation
4. **Remote Code Execution (RCE)** - Unsafe code execution
5. **Path Traversal** - Directory traversal attacks
6. **Command Injection** - OS command injection
7. **LDAP Injection** - Unsanitized LDAP queries
8. **XML Injection** - Malicious XML payloads
9. **Insecure Deserialization** - Unsafe object deserialization
10. **Unsafe Cryptography** - Weak encryption/hashing

## 🔧 Configuration

### Environment Variables

```bash
# .env file
QDRANT_HOST=localhost
QDRANT_PORT=6333
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=false
LOG_LEVEL=INFO
```

### Settings File

Edit `config/settings.py` to:
- Change models
- Adjust confidence thresholds
- Modify prompt templates
- Configure retraining parameters

## 📚 API Endpoints

### Analysis

- `POST /analyze` - Analyze single code snippet
- `POST /batch_analyze` - Analyze multiple snippets
- `POST /analyze/{vulnerability_type}` - Analyze for specific vulnerability

### Retraining

- `GET /retraining/status` - Get retraining status
- `POST /retraining/trigger` - Manually trigger retraining
- `GET /retraining/logs` - Get retraining event history

### Knowledge Graph

- `GET /knowledge_graph/stats` - Graph statistics
- `GET /knowledge_graph/vulnerabilities/{vuln_type}` - Vulnerability info
- `POST /knowledge_graph/export` - Export graph
- `POST /knowledge_graph/import` - Import graph

### System

- `GET /health` - Health check
- `POST /qdrant/initialize` - Initialize collection
- `GET /qdrant/collection_info` - Collection info

## 🐛 Troubleshooting

### Qdrant Connection Error

```
ConnectionError: Failed to connect to Qdrant
```

**Solution**: Ensure Qdrant is running:
```bash
docker ps | grep qdrant
docker run -p 6333:6333 qdrant/qdrant
```

### Out of Memory Error

```
RuntimeError: CUDA out of memory
```

**Solution**: Use CPU or quantized model:
```python
# In llm_service.py
self.device = "cpu"
```

### Slow Inference

- Reduce batch size in `config/settings.py`
- Use TinyLlama instead of Phi-2
- Enable GPU acceleration if available

### Model Download Issues

```bash
# Pre-download models
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
python -c "from transformers import AutoModel; AutoModel.from_pretrained('TinyLlama/TinyLlama-1.1B-Chat-v1.0')"
```

## 🚀 Deployment

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "api/main.py"]
```

### Build and Run

```bash
docker build -t vuln-detector .
docker run -p 8000:8000 -e QDRANT_HOST=qdrant vuln-detector
```

## 📖 Documentation

- **Model Selection**: See `config/settings.py`
- **API Schema**: Visit `http://localhost:8000/docs` (Swagger)
- **Prompts**: See `config/settings.py` `PROMPTS` dictionary
- **Examples**: Check `tests/` directory

## 📝 Citation & References

- **Sentence Transformers**: https://www.sbert.net/
- **Qdrant Vector DB**: https://qdrant.tech/
- **TinyLlama**: https://github.com/jzhang38/TinyLlama
- **Knowledge Graphs**: https://networkx.org/
- **RAG Pattern**: https://arxiv.org/abs/2005.11401

## 📄 License

MIT License - Feel free to use in your projects

## 🤝 Contributing

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Check documentation
- Review test cases for usage examples

---

## 🎓 Learning Resources

- **RAG**: https://www.pinecone.io/learn/retrieval-augmented-generation/
- **Vector Databases**: https://www.pinecone.io/learn/vector-database/
- **Knowledge Graphs**: https://en.wikipedia.org/wiki/Knowledge_graph
- **Local LLMs**: https://huggingface.co/spaces/HuggingFaceH4/open_llm_leaderboard

---

**Built with ❤️ for secure code analysis**
