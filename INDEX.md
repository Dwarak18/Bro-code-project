"""
INDEX & NAVIGATION GUIDE
========================

Start here to find what you need!
"""

# 🎯 FOR DIFFERENT AUDIENCES

## I'm new to this project - Where do I start?
1. ✅ Start here: **README.md** (overview & features)
2. Then read: **QUICKSTART.md** (step-by-step setup)
3. Reference: **EXAMPLES.py** (copy-paste code examples)
4. Visit: http://localhost:8000/docs (interactive API)

## I want to understand the system architecture
1. Read: **ARCHITECTURE.md** (detailed system design)
2. See: **MANIFEST.md** (complete file listing)
3. Check: **config/settings.py** (all configuration)
4. Study: Flow diagrams in ARCHITECTURE.md

## I want to integrate this into my code
1. Look at: **EXAMPLES.py** (real integration examples)
2. Run: **quickstart.sh** (full setup)
3. Test: Copy examples from EXAMPLES.py
4. Deploy: Follow deployment section in README.md

## I want to customize/extend the system
1. Check: **Customization** section in QUICKSTART.md
2. Edit: **config/settings.py** (models, prompts, thresholds)
3. Add: New vulnerability types in settings.py
4. Retrain: Use **retrain/retrain_manager.py**

## I'm facing problems
1. Check: **Troubleshooting** section in README.md
2. Review: Logs in the logs/ directory
3. Test: Run **tests/test_services.py**
4. Verify: Run `curl http://localhost:8000/health`

## I want to improve/contribute
1. Study: **tests/test_services.py** (testing patterns)
2. Review: Code style in existing files
3. Check: CONTRIBUTING guidelines (if any)
4. Submit: Pull request with tests


# 📚 DOCUMENTATION FILES

## README.md (START HERE)
- 📖 Complete user guide
- 🎯 Features overview
- 📦 Installation instructions
- 🚀 Quick start
- 💻 Usage examples
- 🔧 Configuration guide
- ⚙️ API reference
- 🐛 Troubleshooting
- 📊 Performance metrics
- 📋 Supported vulnerabilities

## ARCHITECTURE.md (DEEP DIVE)
- 🏗️ System architecture overview
- 📊 Data flow diagrams
- 🔧 Component details
- 📈 Confidence calculation formula
- 🧮 Knowledge graph structure
- 🔄 Retraining cycle explanation
- 📈 Performance characteristics
- 🚀 Scaling considerations
- 🔐 Security analysis

## QUICKSTART.md (IMPLEMENTATION)
- ⚡ Step-by-step installation
- 🐳 Qdrant setup
- 📊 Data initialization
- 🧪 Basic usage
- 💼 Workflow examples
- 🎛️ Customization guide
- 🐛 Troubleshooting solutions
- 📋 Common scenarios
- 🔌 API reference quick start

## SUMMARY.md (OVERVIEW)
- ✅ Complete deliverables
- 🎯 Key features
- 📁 File inventory
- 📊 Line counts
- 🧠 Architecture summary
- 📋 Data structures
- 🔧 Customization points
- 📦 Dependencies
- ✨ Quality metrics

## MANIFEST.md (DETAILED INDEX)
- 📋 Complete file listing
- 🔍 File descriptions
- 📊 Code statistics
- 🎯 Getting started guide
- ✅ Verification checklist

## EXAMPLES.py (CODE SAMPLES)
- 🔍 Analysis example
- 🚀 XSS detection
- 📦 Batch analysis
- 🔄 Retraining monitoring
- 📊 Knowledge graph exploration
- ✅ System health check


# 🔧 CORE COMPONENTS

## Services (services/)

### embedding_service.py
- 🎯 Purpose: Generate code embeddings
- 📦 Model: SentenceTransformer (all-MiniLM-L6-v2)
- ⚡ Speed: ~100ms per code
- 📐 Output: 384-dimensional vectors
- 🔧 Key method: `embed_single()`, `embed_batch()`

### qdrant_service.py
- 🎯 Purpose: Vector similarity search
- 📦 Database: Qdrant
- ⚡ Speed: ~50ms per search
- 🔧 Key methods: `search()`, `upsert_points()`

### llm_service.py
- 🎯 Purpose: Local LLM reasoning
- 📦 Models: TinyLlama (default) or Phi-2
- ⚡ Speed: 500ms-1s per analysis
- 🔧 Key methods: `analyze_vulnerability()`, `generate_response()`

### confidence_scorer.py
- 🎯 Purpose: Multi-component confidence
- 📦 Components: Similarity, Retrieval, Consistency
- 📊 Output: 0.0-1.0 score + HIGH/MEDIUM/LOW level
- 🔧 Key method: `calculate_final_confidence()`

## Retraining (retrain/)

### knowledge_graph.py
- 🎯 Purpose: Vulnerability relationships
- 📦 Graph: NetworkX directed graph
- 🔗 Relationships: similar_to, mitigated_by, exploited_by
- 🔧 Key methods: `add_relationship()`, `get_fix_suggestions()`

### retrain_manager.py
- 🎯 Purpose: Continuous improvement
- 🔄 Trigger: Accumulate 10+ samples
- 📤 Process: Re-embed, update Qdrant, fine-tune
- 🔧 Key methods: `add_sample()`, `trigger_retraining()`

## API (api/)

### main.py
- 🎯 Purpose: REST API server
- 🌐 Framework: FastAPI
- 📊 Port: 8000
- 🔧 Key endpoints: /analyze, /batch_analyze, /retraining/*, /knowledge_graph/*
- 📖 Docs: http://localhost:8000/docs


# 🚀 COMMON TASKS

### Task: Analyze code for vulnerabilities
→ See: EXAMPLES.py, lines 15-30
→ API: POST /analyze
→ Time: 1.5-2 seconds

### Task: Batch analyze multiple codes
→ See: EXAMPLES.py, lines 47-65
→ API: POST /batch_analyze
→ Time: Linear with number of codes

### Task: Get vulnerability information
→ See: EXAMPLES.py, lines 105-120
→ API: GET /knowledge_graph/vulnerabilities/{type}
→ Returns: Similar vulnerabilities, fixes, attack patterns

### Task: Monitor continuous learning
→ See: EXAMPLES.py, lines 77-88
→ API: GET /retraining/status
→ Check: Pending samples, readiness for retraining

### Task: Add custom vulnerability type
→ Edit: config/settings.py
→ Add: Type to VULNERABILITY_TYPES list
→ Add: Prompts to PROMPTS dict
→ Initialize: Knowledge graph relationships

### Task: Change LLM model
→ Edit: config/settings.py, line: LLM_MODEL
→ Options: TinyLlama, Phi-2, or other HF models

### Task: Retrain on new data
→ See: QUICKSTART.md, Scenario 3
→ Method: Import CSV → trigger retraining
→ Wait: Automatic after 10 samples

### Task: Deploy to production
→ See: README.md → Deployment section
→ Method: Docker containerization
→ Setup: Environment variables, monitoring


# 📊 FILE QUICK REFERENCE

| File | Purpose | Size | Key Takeaway |
|------|---------|------|---|
| README.md | User guide | 600L | Feature overview & setup |
| ARCHITECTURE.md | Design docs | 400L | How system works |
| QUICKSTART.md | Implementation | 500L | Step-by-step guide |
| SUMMARY.md | Project overview | 300L | What's included |
| MANIFEST.md | File index | 400L | Where to find things |
| EXAMPLES.py | Code samples | 150L | Copy-paste examples |
| config/settings.py | Configuration | 140L | All customizable |
| services/*.py | Core AI | 775L | Model implementations |
| retrain/*.py | Learning | 450L | Continuous improvement |
| api/main.py | API | 450L | REST endpoints |
| tests/*.py | Quality | 300L | Testing patterns |


# 🎯 NAVIGATION BY INTENT

Want to...? | Start here | Then see | Key file
---|---|---|---
**Learn what this does** | README.md | ARCHITECTURE.md | -
**Set it up** | QUICKSTART.md | quickstart.sh | requirements.txt
**Use the API** | EXAMPLES.py | http://localhost:8000/docs | api/main.py
**Understand design** | ARCHITECTURE.md | MANIFEST.md | config/settings.py
**Customize it** | QUICKSTART.md:Customization | config/settings.py | -
**Fix a problem** | README.md:Troubleshooting | logs/ | tests/
**Add features** | ARCHITECTURE.md | code files | retrain/
**Deploy it** | README.md:Deployment | .env.example | docker notes
**Improve accuracy** | QUICKSTART.md:Scenario3 | retrain_manager.py | data/
**Run tests** | tests/ | pytest config | test_services.py
**Monitor performance** | EXAMPLES.py:retraining | /retraining/logs | confidence_scorer.py


# 📖 READING ORDER FOR DIFFERENT USERS

### Data Scientist / ML Engineer
1. ARCHITECTURE.md (understand design)
2. services/embedding_service.py (embeddings)
3. services/llm_service.py (LLM)
4. retrain/knowledge_graph.py (graph)
5. retrain/retrain_manager.py (learning)
6. tests/test_services.py (validation)

### Software Engineer / DevOps
1. README.md (overview)
2. QUICKSTART.md (setup)
3. api/main.py (API)
4. config/settings.py (configuration)
5. requirements.txt (dependencies)
6. Docker section in README.md (deployment)

### Security Professional
1. ARCHITECTURE.md (system design)
2. services/llm_service.py (model behavior)
3. config/settings.py (vulnerability types)
4. EXAMPLES.py (analysis examples)
5. tests/test_services.py (test coverage)

### Product Manager / Business User
1. README.md:Features (what it does)
2. EXAMPLES.py (what it outputs)
3. ARCHITECTURE.md:Performance (speed/scale)
4. README.md:Deployment (how to run it)
5. SUMMARY.md (complete overview)


# 🔍 FINDING SPECIFIC INFORMATION

### "How do I...?"

| Question | Answer Location |
|----------|-----------------|
| ...install this? | QUICKSTART.md section 1 |
| ...analyze code? | EXAMPLES.py line 15 |
| ...add vulnerability type? | config/settings.py line 80 |
| ...change model? | config/settings.py line 5 |
| ...fix errors? | README.md:Troubleshooting |
| ...improve accuracy? | QUICKSTART.md:Scenario 3 |
| ...deploy? | README.md:Deployment |
| ...monitor system? | /retraining/status endpoint |
| ...customize confidence? | services/confidence_scorer.py |
| ...understand KG? | retrain/knowledge_graph.py |
| ...run tests? | pytest tests/ |
| ...see code examples? | EXAMPLES.py |

### "Where is...?"

| Item | Location |
|------|----------|
| Configuration | config/settings.py |
| API server | api/main.py |
| Embeddings | services/embedding_service.py |
| Vector DB | services/qdrant_service.py |
| LLM | services/llm_service.py |
| Confidence | services/confidence_scorer.py |
| Knowledge graph | retrain/knowledge_graph.py |
| Retraining | retrain/retrain_manager.py |
| Sample data | data/payload_dataset.csv (generated) |
| Tests | tests/ |
| Setup script | quickstart.sh |
| Examples | EXAMPLES.py |
| Documentation | README.md, ARCHITECTURE.md, QUICKSTART.md |


# ✅ CHECKLIST: AM I READY?

- [ ] Read README.md (understand what this is)
- [ ] Run quickstart.sh (dependencies installed)
- [ ] Start Qdrant (docker run...)
- [ ] Run data/init_qdrant.py (training data loaded)
- [ ] Start api/main.py (server running)
- [ ] Visit http://localhost:8000/docs (API working)
- [ ] Run EXAMPLES.py examples (tested locally)
- [ ] Review ARCHITECTURE.md (understand design)
- [ ] Run tests/test_services.py (everything works)
- [ ] Customize config/settings.py (your preferences)
- [ ] Ready for production!


# 🎓 LEARNING PATH

**Beginner** (just want it working):
1. README.md (overview)
2. QUICKSTART.md (setup)
3. EXAMPLES.py (copy code)
4. Done! ✅

**Intermediate** (want to customize):
1. README.md (full guide)
2. QUICKSTART.md (detailed setup)
3. ARCHITECTURE.md (understand design)
4. config/settings.py (customize)
5. Retrain with your data

**Advanced** (want to extend):
1. All above
2. ARCHITECTURE.md (deep dive)
3. Source code (understand implementation)
4. retrain/knowledge_graph.py (extend KG)
5. Contribute improvements

**Expert** (research/optimization):
1. Complete source code review
2. ARCHITECTURE.md (bottleneck analysis)
3. Experiment with prompts
4. Try different models
5. Publish findings


# 🚀 QUICK REFERENCE

### Installation (5 min)
```bash
bash quickstart.sh
docker run -p 6333:6333 -p 6334:6334 qdrant/qdrant
cd data && python init_qdrant.py
cd ../api && python main.py
```

### First Analysis (1 min)
```python
import requests
response = requests.post("http://localhost:8000/analyze",
                        json={"code": "your_code_here"})
print(response.json())
```

### Check Health (30 sec)
```bash
curl http://localhost:8000/health
```

### View Docs (instant)
```
http://localhost:8000/docs
```

### Run Tests (2 min)
```bash
pytest tests/
```


# 📞 STILL STUCK?

1. Check README.md:Troubleshooting
2. Review logs/ directory for errors
3. Test individual components with unit tests
4. Verify Qdrant is running (curl health)
5. Check API is serving (/docs)
6. Read ARCHITECTURE.md for flow understanding
7. Try EXAMPLES.py code exactly as written

---

**That's it! You're ready to go! 🎉**

Start with **README.md** and follow the links from there.
