"""
Unit tests for vulnerability detection system
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from services.embedding_service import EmbeddingService
from services.confidence_scorer import ConfidenceScorer
from retrain.knowledge_graph import KnowledgeGraph


class TestEmbeddingService:
    """Tests for embedding service"""

    @pytest.fixture
    def embedding_service(self):
        """Create embedding service instance"""
        with patch('services.embedding_service.SentenceTransformer'):
            service = EmbeddingService()
            service.model = MagicMock()
            return service

    def test_embed_single(self, embedding_service):
        """Test single embedding generation"""
        embedding_service.model.encode.return_value = np.array([np.random.rand(384)])
        
        result = embedding_service.embed_single("test code")
        assert result is not None
        assert isinstance(result, np.ndarray)

    def test_embed_batch(self, embedding_service):
        """Test batch embedding generation"""
        batch_size = 5
        embedding_service.model.encode.return_value = np.random.rand(batch_size, 384)
        
        codes = ["code1", "code2", "code3", "code4", "code5"]
        result = embedding_service.embed_batch(codes)
        
        assert result.shape[0] == batch_size
        assert result.shape[1] == 384

    def test_get_embedding_dim(self, embedding_service):
        """Test getting embedding dimension"""
        assert embedding_service.get_embedding_dim() == 384


class TestConfidenceScorer:
    """Tests for confidence scorer"""

    @pytest.fixture
    def scorer(self):
        return ConfidenceScorer()

    def test_classify_confidence_high(self, scorer):
        """Test high confidence classification"""
        result = scorer.classify_confidence(0.85)
        assert result == "HIGH"

    def test_classify_confidence_medium(self, scorer):
        """Test medium confidence classification"""
        result = scorer.classify_confidence(0.60)
        assert result == "MEDIUM"

    def test_classify_confidence_low(self, scorer):
        """Test low confidence classification"""
        result = scorer.classify_confidence(0.30)
        assert result == "LOW"

    def test_calculate_ensemble_confidence_equal_weights(self, scorer):
        """Test ensemble confidence with equal weights"""
        scores = {"score1": 0.8, "score2": 0.6, "score3": 0.7}
        result = scorer.calculate_ensemble_confidence(scores)
        
        expected = (0.8 + 0.6 + 0.7) / 3
        assert abs(result - expected) < 0.01

    def test_calculate_ensemble_confidence_custom_weights(self, scorer):
        """Test ensemble confidence with custom weights"""
        scores = {"score1": 0.8, "score2": 0.6}
        weights = {"score1": 0.7, "score2": 0.3}
        result = scorer.calculate_ensemble_confidence(scores, weights)
        
        expected = (0.8 * 0.7 + 0.6 * 0.3) / 1.0
        assert abs(result - expected) < 0.01

    def test_record_and_retrieve_prediction(self, scorer):
        """Test recording and retrieving predictions"""
        scorer.record_prediction("code_1", {"label": "malicious", "confidence": 0.85})
        
        history = scorer.get_prediction_history("code_1")
        assert len(history) == 1
        assert history[0]["label"] == "malicious"


class TestKnowledgeGraph:
    """Tests for knowledge graph"""

    @pytest.fixture
    def graph(self):
        return KnowledgeGraph()

    def test_add_vulnerability_node(self, graph):
        """Test adding vulnerability node"""
        graph.add_vulnerability_node("sql_injection", {"occurrence_count": 1})
        
        assert "sql_injection" in graph.graph.nodes()
        node_data = graph.graph.nodes["sql_injection"]
        assert node_data["occurrence_count"] == 1

    def test_add_relationship(self, graph):
        """Test adding relationship between vulnerabilities"""
        graph.add_vulnerability_node("sql_injection")
        graph.add_vulnerability_node("command_injection")
        graph.add_relationship("sql_injection", "command_injection", "similar_to", weight=0.8)
        
        assert graph.graph.has_edge("sql_injection", "command_injection")
        edge_data = graph.graph.edges["sql_injection", "command_injection"]
        assert edge_data["relation_type"] == "similar_to"
        assert edge_data["weight"] == 0.8

    def test_get_similar_vulnerabilities(self, graph):
        """Test finding similar vulnerabilities"""
        graph.add_vulnerability_node("sql_injection")
        graph.add_vulnerability_node("ldap_injection")
        graph.add_vulnerability_node("xml_injection")
        
        graph.add_relationship("sql_injection", "ldap_injection", "similar_to", weight=0.8)
        graph.add_relationship("sql_injection", "xml_injection", "similar_to", weight=0.7)
        
        similar = graph.get_similar_vulnerabilities("sql_injection")
        assert len(similar) >= 2

    def test_get_fix_suggestions(self, graph):
        """Test getting fix suggestions"""
        graph.add_vulnerability_node("sql_injection")
        graph.add_relationship("sql_injection", "parameterized_queries", "mitigated_by")
        
        fixes = graph.get_fix_suggestions("sql_injection")
        assert len(fixes) > 0
        assert fixes[0]["fix"] == "parameterized_queries"

    def test_update_node_statistics(self, graph):
        """Test updating node statistics"""
        graph.add_vulnerability_node("sql_injection", {"occurrence_count": 0})
        graph.update_node_statistics("sql_injection", confidence=0.85, risk_level="HIGH")
        
        node_data = graph.graph.nodes["sql_injection"]
        assert node_data["occurrence_count"] == 1
        assert node_data["avg_confidence"] == 0.85

    def test_initialize_vulnerability_graph(self, graph):
        """Test graph initialization"""
        graph.initialize_vulnerability_graph()
        
        stats = graph.get_graph_stats()
        assert stats["num_nodes"] > 0
        assert stats["num_edges"] > 0

    def test_get_graph_stats(self, graph):
        """Test getting graph statistics"""
        graph.add_vulnerability_node("sql_injection")
        graph.add_vulnerability_node("xss")
        graph.add_relationship("sql_injection", "xss", "related")
        
        stats = graph.get_graph_stats()
        assert stats["num_nodes"] == 2
        assert stats["num_edges"] == 1


class TestIntegration:
    """Integration tests"""

    def test_confidence_calculation_flow(self):
        """Test complete confidence calculation flow"""
        scorer = ConfidenceScorer()
        
        # Simulate retrieval results
        retrieved = [
            {"score": 0.85},
            {"score": 0.78},
            {"score": 0.72}
        ]
        
        retrieval_conf = scorer.calculate_retrieval_confidence(retrieved)
        assert 0.7 <= retrieval_conf <= 0.9

    def test_knowledge_graph_flow(self):
        """Test complete knowledge graph flow"""
        graph = KnowledgeGraph()
        graph.initialize_vulnerability_graph()
        
        # Update with prediction
        graph.update_node_statistics("sql_injection", confidence=0.9, risk_level="HIGH")
        
        # Get information
        similar = graph.get_similar_vulnerabilities("sql_injection")
        fixes = graph.get_fix_suggestions("sql_injection")
        
        assert isinstance(similar, list)
        assert isinstance(fixes, list)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
