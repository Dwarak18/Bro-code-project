"""
Comprehensive System Architecture Documentation
"""

# SYSTEM ARCHITECTURE OVERVIEW
# =============================

## 1. DATA FLOW

┌─────────────────────────────────────────────────────────────────────┐
│                        USER REQUEST                                 │
│                   POST /analyze {code}                              │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                  1. EMBEDDING GENERATION                            │
│              SentenceTransformer (all-MiniLM-L6-v2)                │
│                   384-dimensional vectors                           │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│              2. VECTOR SIMILARITY SEARCH (Qdrant)                  │
│            Retrieve 5 most similar code examples                    │
│         with pre-computed vulnerability labels                      │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│             3. KNOWLEDGE GRAPH ENRICHMENT (NetworkX)               │
│         - Find related vulnerabilities (similar_to edges)          │
│         - Get mitigation strategies (mitigated_by edges)           │
│         - Identify attack patterns (exploited_by edges)            │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│         4. LOCAL LLM ANALYSIS (TinyLlama/Phi-2)                    │
│         - Explain the vulnerability with context                   │
│         - Generate fix suggestions                                  │
│         - Assess risk level (HIGH/MEDIUM/LOW)                      │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│           5. CONFIDENCE SCORING (Multi-component)                  │
│                                                                     │
│  Similarity Conf (40%) ─┐                                          │
│  Retrieval Conf  (35%) ─┼──► Ensemble ──► Final Confidence        │
│  Consistency Conf(25%) ─┘                 (0.0 - 1.0)              │
│                                           (HIGH/MEDIUM/LOW)        │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   6. VERDICT & RECOMMENDATIONS                      │
│                  - Label (malicious/benign)                         │
│                  - Confidence score                                 │
│                  - Explanation                                      │
│                  - Fix suggestion                                   │
│                  - Related vulnerabilities                          │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│              7. LOGGING & RETRAINING PIPELINE                       │
│                                                                     │
│  Add to buffer ──► Check Threshold ──┐                             │
│                       (N ≥ 10)        │                            │
│                                       ├──► Trigger Retraining      │
│                                       │    - Re-embed              │
│                                       │    - Update Qdrant         │
│                                       │    - Fine-tune model       │
│                                       │    - Update KG stats       │
│                                       └──► Clear buffer            │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │  Return API │
                    │  Response   │
                    └─────────────┘


## 2. COMPONENT DETAILS

### A. Embedding Service
   - Model: SentenceTransformer (all-MiniLM-L6-v2)
   - Input: Code snippet (string)
   - Output: 384-dimensional vector
   - Methods:
     * embed_single(code) → np.ndarray
     * embed_batch(codes) → np.ndarray (2D)
     * fine_tune(train_data, epochs)

### B. Vector Database (Qdrant)
   - Purpose: Fast semantic search of similar code
   - Storage: 384-dimensional vectors with metadata
   - Operations:
     * create_collection()
     * upsert_points()
     * search()
     * delete_collection()
   - Payload includes: code, vuln_type, label, confidence

### C. LLM Service
   - Model: TinyLlama-1.1B (or Phi-2)
   - Purpose: Reasoning and analysis
   - Tasks:
     * analyze_vulnerability() → explanation, fix, risk_level
     * classify_vulnerability() → vulnerability_type, confidence
     * batch_analyze()

### D. Confidence Scorer
   - Components:
     * Similarity: Cosine similarity to retrieved examples
     * Retrieval: Quality of vector search results
     * Consistency: Agreement with past predictions
   - Output: Combined confidence score (0.0-1.0)
   - Classification: HIGH (≥0.75) / MEDIUM (≥0.50) / LOW

### E. Knowledge Graph (NetworkX)
   - Nodes: Vulnerability types
   - Edges: Relationships (similar_to, mitigated_by, exploited_by)
   - Updates: Statistics based on new predictions
   - Queries:
     * get_similar_vulnerabilities()
     * get_fix_suggestions()
     * find_attack_patterns()

### F. Retraining Manager
   - Trigger: Accumulate 10+ new samples
   - Process:
     1. Convert new samples to embeddings
     2. Upsert to Qdrant
     3. Fine-tune embedding model
     4. Update knowledge graph statistics
     5. Clear buffer for next cycle
   - Status tracking & logging

### G. FastAPI Backend
   - Port: 8000
   - Endpoints: /analyze, /batch_analyze, /retraining/*, /knowledge_graph/*
   - Response Format: JSON with structured vulnerability analysis


## 3. DATA STRUCTURES

### Vulnerability Analysis Result
{
  "code_snippet": str,
  "label": "malicious" | "benign",
  "confidence": float (0.0-1.0),
  "confidence_level": "HIGH" | "MEDIUM" | "LOW",
  "vulnerability_type": str,
  "explanation": str,
  "fix_suggestion": str,
  "risk_level": "HIGH" | "MEDIUM" | "LOW",
  "similar_examples": List[Dict],  # From Qdrant
  "related_vulnerabilities": List[Dict],  # From KG
  "mitigations": List[Dict]  # From KG
}

### Confidence Components
{
  "final_confidence": float,
  "confidence_level": str,
  "component_scores": {
    "similarity": float,
    "retrieval": float,
    "consistency": float
  }
}

### Knowledge Graph Node
{
  "node_id": str,
  "occurrence_count": int,
  "avg_confidence": float,
  "avg_risk_level": str,
  "created_at": timestamp,
  "last_seen": timestamp
}


## 4. RETRAINING CYCLE

Sample Collection Phase:
├── Prediction made with confidence score
├── Sample added to buffer
└── Check trigger condition

Retraining Phase (when N ≥ 10):
├── Load new samples from buffer
├── Generate embeddings
├── Update Qdrant collection
├── Fine-tune SentenceTransformer
├── Update KG statistics
├── Log event
└── Clear buffer

Post-Retraining:
├── Model is more accurate
├── Embeddings reflect new patterns
├── Knowledge graph has latest statistics
└── Ready for next cycle


## 5. CONFIDENCE CALCULATION FORMULA

Final Confidence = (
    0.40 × Similarity_Confidence +
    0.35 × Retrieval_Confidence +
    0.25 × Consistency_Confidence
)

Where:
- Similarity_Confidence = avg(cosine_similarity(query, retrieved_vectors))
- Retrieval_Confidence = avg(search_scores[:5])
- Consistency_Confidence = agreement_ratio(past_predictions)


## 6. KNOWLEDGE GRAPH STRUCTURE

Vulnerability Nodes:
- sql_injection
- xss
- csrf
- rce
- path_traversal
- command_injection
- ldap_injection
- xml_injection
- insecure_deserialization
- unsafe_crypto

Edge Types and Weights:
- similar_to (0.8): Similar exploitation method
- mitigated_by (1.0): Direct mitigation
- prevented_by (0.9): Prevention strategy
- exploited_by (0.7): Attack pattern
- causes (0.6): Consequence relationship


## 7. MODEL SELECTION & PERFORMANCE

SentenceTransformer (all-MiniLM-L6-v2):
├── Size: 22 MB
├── Dimension: 384
├── Inference: ~100ms
└── Best for: Fast semantic search

TinyLlama-1.1B-Chat:
├── Size: 2.5 GB
├── Inference: ~500ms-1s
├── RAM needed: 4-6 GB
└── Best for: CPU inference, resource-constrained

Phi-2:
├── Size: 5.5 GB
├── Inference: ~1-2s
├── RAM needed: 8+ GB
└── Best for: Better quality, GPU available


## 8. API RESPONSE EXAMPLES

Request:
```json
{
  "code": "query = 'SELECT * FROM users WHERE id = ' + str(user_id)"
}
```

Response:
```json
{
  "code_snippet": "query = 'SELECT * FROM users WHERE id = ' + str(user_id)",
  "label": "malicious",
  "confidence": 0.87,
  "confidence_level": "HIGH",
  "vulnerability_type": "sql_injection",
  "explanation": "SQL injection: user input directly concatenated...",
  "fix_suggestion": "Use parameterized queries...",
  "risk_level": "HIGH",
  "similar_examples": [...],
  "related_vulnerabilities": [
    {"vulnerability": "ldap_injection", "relation": "similar_to", "weight": 0.8}
  ],
  "mitigations": [
    {"fix": "parameterized_queries", "relation": "mitigated_by", "weight": 1.0}
  ]
}
```


## 9. PERFORMANCE CHARACTERISTICS

Latency Breakdown (typical M1 Mac):
┌────────────────────────────────────────────┐
│ Component              │ Latency  │ %      │
├────────────────────────┼──────────┼────────┤
│ Embedding              │ ~100ms   │ 5-7%   │
│ Vector Search          │ ~50ms    │ 3-5%   │
│ LLM Inference          │ ~800ms   │ 40-50% │
│ KG Queries             │ ~50ms    │ 3-5%   │
│ Confidence Scoring     │ ~100ms   │ 5-7%   │
│ API Overhead           │ ~100ms   │ 5-10%  │
├────────────────────────┼──────────┼────────┤
│ TOTAL                  │ ~1.2-2s  │ 100%   │
└────────────────────────────────────────────┘

Bottleneck: LLM inference is the primary latency contributor


## 10. SCALING CONSIDERATIONS

Single Instance (current):
- Max QPS: ~0.5-1 req/sec (due to LLM latency)
- Max samples: Limited by RAM
- Suitable for: Development, testing, on-premise deployment

Scaling Options:
1. Async Processing: Queue analysis requests
2. Load Balancing: Multiple API instances
3. Batch Processing: Accumulate requests, analyze together
4. Model Optimization: Quantization, distillation
5. Caching: Store results for identical code


## 11. SECURITY CONSIDERATIONS

✓ No external API calls (local-only)
✓ No data transmission outside system
✓ Configurable LLM (can audit prompts)
✓ Knowledge graph is transparent
✓ Audit trail of predictions
✓ Can run air-gapped

⚠ LLM outputs may not be deterministic
⚠ Model weights are not cryptographically signed
⚠ Vulnerable to prompt injection in analyze endpoint


## 12. MONITORING & OBSERVABILITY

Metrics to Track:
- Prediction confidence distribution
- Retraining frequency
- Model performance (accuracy, precision, recall)
- API response times
- Qdrant query performance
- Knowledge graph evolution
- Sample collection rate
- False positive/negative rates

Logging:
- All predictions logged with confidence
- Retraining events logged with samples used
- API errors and exceptions logged
- Knowledge graph updates logged
- Performance metrics available via /metrics endpoint
