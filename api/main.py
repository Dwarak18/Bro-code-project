"""
FastAPI Backend: REST API for vulnerability analysis system
"""

import logging
import sys
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import uvicorn

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import API_HOST, API_PORT, DEBUG
from services.embedding_service import EmbeddingService
from services.qdrant_service import QdrantService
from services.llm_service import LLMService
from services.confidence_scorer import ConfidenceScorer
from retrain.knowledge_graph import KnowledgeGraph
from retrain.retrain_manager import RetrainingManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize services
embedding_service = EmbeddingService()
qdrant_service = QdrantService()
llm_service = LLMService()
confidence_scorer = ConfidenceScorer()
knowledge_graph = KnowledgeGraph()
knowledge_graph.initialize_vulnerability_graph()
retrain_manager = RetrainingManager(embedding_service, qdrant_service, knowledge_graph)

# Create FastAPI app
app = FastAPI(
    title="Vulnerability Detection API",
    description="Local AI system for code vulnerability analysis",
    version="1.0.0"
)


# Pydantic models
class CodeAnalysisRequest(BaseModel):
    code: str
    vulnerability_type: Optional[str] = None


class VulnerabilityAnalysis(BaseModel):
    code_snippet: str
    label: str
    confidence: float
    confidence_level: str
    vulnerability_type: str
    explanation: str
    fix_suggestion: str
    risk_level: str
    similar_examples: Optional[List[Dict]] = None
    related_vulnerabilities: Optional[List[Dict]] = None
    mitigations: Optional[List[Dict]] = None


class BatchAnalysisRequest(BaseModel):
    codes: List[str]
    vulnerability_type: Optional[str] = None


class RetrainingStatus(BaseModel):
    pending_samples: int
    threshold: int
    ready: bool
    last_event: Optional[Dict]


# Routes
@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "embedding": "ready",
            "qdrant": "ready",
            "llm": "ready",
            "knowledge_graph": "ready"
        }
    }


@app.post("/analyze", response_model=VulnerabilityAnalysis)
def analyze_code(request: CodeAnalysisRequest):
    """
    Analyze code for vulnerabilities

    Args:
        request: CodeAnalysisRequest with code and optional vulnerability type

    Returns:
        VulnerabilityAnalysis with detection results
    """
    try:
        code = request.code.strip()
        if not code:
            raise HTTPException(status_code=400, detail="Code snippet cannot be empty")

        # Generate embedding
        query_vector = embedding_service.embed_single(code)

        # Retrieve similar examples from Qdrant
        retrieved_results = qdrant_service.search(
            collection_name="vulnerabilities",
            query_vector=query_vector.tolist(),
            limit=5
        )

        # Calculate retrieval confidence
        retrieval_conf = confidence_scorer.calculate_retrieval_confidence(retrieved_results)

        # Calculate similarity confidence
        if retrieved_results:
            retrieved_vectors = [result['payload']['vector'] if 'vector' in result['payload'] 
                               else query_vector for result in retrieved_results]
            # For now, use retrieval score as similarity
            similarity_conf = retrieval_conf
        else:
            similarity_conf = 0.0

        # Classify vulnerability if not provided
        if request.vulnerability_type:
            vuln_type = request.vulnerability_type
        else:
            classification = llm_service.classify_vulnerability(code)
            # Extract from classification (simplified)
            vuln_type = "sql_injection"  # Default for demo

        # Analyze vulnerability using LLM with retrieved context
        analysis = llm_service.analyze_vulnerability(code, vuln_type, retrieved_results)

        # Calculate final confidence
        confidence_result = confidence_scorer.calculate_final_confidence(
            similarity_conf=similarity_conf,
            retrieval_conf=retrieval_conf
        )

        final_confidence = confidence_result["final_confidence"]
        confidence_level = confidence_result["confidence_level"]

        # Determine label
        label = "malicious" if final_confidence > 0.5 else "benign"

        # Get similar vulnerabilities from knowledge graph
        similar_vulns = knowledge_graph.get_similar_vulnerabilities(vuln_type)

        # Get mitigations from knowledge graph
        mitigations = knowledge_graph.get_fix_suggestions(vuln_type)

        # Add to retraining samples
        retrain_manager.add_sample(
            code=code,
            vulnerability_type=vuln_type,
            label=label,
            confidence=final_confidence,
            explanation=analysis.get('explanation', '')
        )

        # Record prediction
        confidence_scorer.record_prediction(
            code_id=str(hash(code)),
            prediction={
                "label": label,
                "confidence": final_confidence,
                "vulnerability_type": vuln_type
            }
        )

        return VulnerabilityAnalysis(
            code_snippet=code,
            label=label,
            confidence=final_confidence,
            confidence_level=confidence_level,
            vulnerability_type=vuln_type,
            explanation=analysis.get('explanation', ''),
            fix_suggestion=analysis.get('fix_suggestion', ''),
            risk_level=analysis.get('risk_level', 'MEDIUM'),
            similar_examples=[r.get('payload', {}) for r in retrieved_results[:3]],
            related_vulnerabilities=similar_vulns,
            mitigations=mitigations
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing code: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/batch_analyze")
def batch_analyze(request: BatchAnalysisRequest):
    """
    Analyze multiple code snippets

    Args:
        request: BatchAnalysisRequest with list of codes

    Returns:
        List of VulnerabilityAnalysis results
    """
    try:
        results = []
        for code in request.codes:
            result = analyze_code(CodeAnalysisRequest(code=code, vulnerability_type=request.vulnerability_type))
            results.append(result)
        return {"analyses": results, "count": len(results)}
    except Exception as e:
        logger.error(f"Error in batch analysis: {e}")
        raise HTTPException(status_code=500, detail=f"Batch analysis failed: {str(e)}")


@app.get("/retraining/status", response_model=RetrainingStatus)
def get_retraining_status():
    """Get current retraining status"""
    try:
        status = retrain_manager.get_retraining_status()
        return RetrainingStatus(
            pending_samples=status['pending_samples'],
            threshold=status['retrain_threshold'],
            ready=status['ready_for_retraining'],
            last_event=status['last_retraining']
        )
    except Exception as e:
        logger.error(f"Error getting retraining status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/retraining/trigger")
def trigger_retraining():
    """Manually trigger retraining"""
    try:
        success = retrain_manager.trigger_retraining()
        return {
            "success": success,
            "message": "Retraining triggered" if success else "Retraining failed or insufficient samples"
        }
    except Exception as e:
        logger.error(f"Error triggering retraining: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/knowledge_graph/stats")
def get_graph_stats():
    """Get knowledge graph statistics"""
    try:
        stats = knowledge_graph.get_graph_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting graph stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/knowledge_graph/vulnerabilities/{vuln_type}")
def get_vulnerability_info(vuln_type: str):
    """Get information about a specific vulnerability from the knowledge graph"""
    try:
        similar = knowledge_graph.get_similar_vulnerabilities(vuln_type)
        fixes = knowledge_graph.get_fix_suggestions(vuln_type)
        patterns = knowledge_graph.find_attack_patterns(vuln_type)

        return {
            "vulnerability_type": vuln_type,
            "similar": similar,
            "fixes": fixes,
            "attack_patterns": patterns
        }
    except Exception as e:
        logger.error(f"Error getting vulnerability info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/retraining/logs")
def get_retraining_logs():
    """Get retraining event logs"""
    try:
        logs = retrain_manager.get_retraining_log()
        return {"logs": logs, "total_events": len(logs)}
    except Exception as e:
        logger.error(f"Error getting retraining logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/qdrant/collection_info")
def get_collection_info():
    """Get information about the Qdrant collection"""
    try:
        info = qdrant_service.get_collection_info("vulnerabilities")
        return info or {"error": "Collection not found"}
    except Exception as e:
        logger.error(f"Error getting collection info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/qdrant/initialize")
def initialize_collection():
    """Initialize the Qdrant collection"""
    try:
        # Create collection if it doesn't exist
        if not qdrant_service.collection_exists("vulnerabilities"):
            qdrant_service.create_collection("vulnerabilities")
            return {"message": "Collection created successfully"}
        else:
            return {"message": "Collection already exists"}
    except Exception as e:
        logger.error(f"Error initializing collection: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    logger.info(f"Starting Vulnerability Detection API on {API_HOST}:{API_PORT}")
    uvicorn.run(app, host=API_HOST, port=API_PORT)
