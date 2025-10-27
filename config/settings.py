# Configuration settings for vulnerability detection system

import os
from dotenv import load_dotenv

load_dotenv()

# Model Configuration
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
LLM_MODEL = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"  # or "microsoft/phi-2"
EMBEDDING_DIM = 384

# Qdrant Configuration
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", 6333))
QDRANT_COLLECTION = "vulnerabilities"

# API Configuration
API_HOST = "0.0.0.0"
API_PORT = int(os.getenv("API_PORT", 8000))
DEBUG = os.getenv("DEBUG", "false").lower() == "true"

# Confidence Thresholds
CONFIDENCE_THRESHOLD_HIGH = 0.75
CONFIDENCE_THRESHOLD_MEDIUM = 0.50
CONFIDENCE_THRESHOLD_LOW = 0.25

# Retraining Configuration
RETRAIN_TRIGGER_THRESHOLD = 10  # Trigger retraining after N new samples
RETRAIN_BATCH_SIZE = 32
RETRAIN_EPOCHS = 1

# Vulnerability Types
VULNERABILITY_TYPES = [
    "sql_injection",
    "xss",
    "csrf",
    "rce",
    "path_traversal",
    "command_injection",
    "ldap_injection",
    "xml_injection",
    "insecure_deserialization",
    "unsafe_crypto"
]

# Prompt Templates
PROMPTS = {
    "sql_injection": {
        "explain": "Analyze the following code for SQL injection vulnerabilities:\n{code}\n\nProvide a detailed explanation of the vulnerability.",
        "fix": "Provide a secure fix for the SQL injection vulnerability in the following code:\n{code}",
        "risk": "Rate the risk level (HIGH, MEDIUM, LOW) for SQL injection in the following code:\n{code}"
    },
    "xss": {
        "explain": "Analyze the following code for Cross-Site Scripting (XSS) vulnerabilities:\n{code}\n\nProvide a detailed explanation.",
        "fix": "Provide a secure fix for the XSS vulnerability in the following code:\n{code}",
        "risk": "Rate the risk level (HIGH, MEDIUM, LOW) for XSS in the following code:\n{code}"
    },
    "csrf": {
        "explain": "Analyze the following code for CSRF vulnerabilities:\n{code}\n\nProvide a detailed explanation.",
        "fix": "Provide a secure fix for the CSRF vulnerability in the following code:\n{code}",
        "risk": "Rate the risk level (HIGH, MEDIUM, LOW) for CSRF in the following code:\n{code}"
    },
    "rce": {
        "explain": "Analyze the following code for Remote Code Execution (RCE) vulnerabilities:\n{code}\n\nProvide a detailed explanation.",
        "fix": "Provide a secure fix for the RCE vulnerability in the following code:\n{code}",
        "risk": "Rate the risk level (HIGH, MEDIUM, LOW) for RCE in the following code:\n{code}"
    },
    "path_traversal": {
        "explain": "Analyze the following code for Path Traversal vulnerabilities:\n{code}\n\nProvide a detailed explanation.",
        "fix": "Provide a secure fix for the Path Traversal vulnerability in the following code:\n{code}",
        "risk": "Rate the risk level (HIGH, MEDIUM, LOW) for Path Traversal in the following code:\n{code}"
    }
}

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "logs/vulnerability_detector.log")

# Cache Configuration
ENABLE_CACHE = True
CACHE_TTL = 3600  # seconds

# Knowledge Graph Configuration
GRAPH_DB_TYPE = "networkx"  # or "neo4j"
