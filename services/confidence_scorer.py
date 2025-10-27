"""
Confidence Scoring System: Dynamic confidence calculation for predictions
"""

import logging
from typing import Dict, List, Any
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from config.settings import CONFIDENCE_THRESHOLD_HIGH, CONFIDENCE_THRESHOLD_MEDIUM

logger = logging.getLogger(__name__)


class ConfidenceScorer:
    """Service for calculating and managing prediction confidence"""

    def __init__(self):
        """Initialize confidence scorer"""
        self.score_history = {}
        logger.info("Initialized confidence scorer")

    def calculate_similarity_confidence(self, query_vector: np.ndarray, 
                                       retrieved_vectors: List[np.ndarray]) -> float:
        """
        Calculate confidence based on similarity to retrieved examples

        Args:
            query_vector: Query embedding vector
            retrieved_vectors: List of retrieved similar embeddings

        Returns:
            Confidence score (0.0 - 1.0)
        """
        try:
            if not retrieved_vectors:
                return 0.0

            similarities = []
            for vec in retrieved_vectors:
                sim = cosine_similarity([query_vector], [vec])[0][0]
                similarities.append(sim)

            # Use average of top similarities
            confidence = np.mean(similarities)
            confidence = float(np.clip(confidence, 0.0, 1.0))
            return confidence
        except Exception as e:
            logger.error(f"Error calculating similarity confidence: {e}")
            return 0.0

    def calculate_ensemble_confidence(self, scores: Dict[str, float], 
                                     weights: Dict[str, float] = None) -> float:
        """
        Calculate confidence from multiple scoring sources

        Args:
            scores: Dictionary of score_name: score_value
            weights: Dictionary of score_name: weight (defaults to equal weights)

        Returns:
            Weighted confidence score
        """
        try:
            if not scores:
                return 0.0

            if weights is None:
                weights = {name: 1.0 / len(scores) for name in scores}

            total_weight = sum(weights.values())
            weighted_score = sum(
                scores.get(name, 0.0) * weights.get(name, 0.0)
                for name in scores
            )

            confidence = weighted_score / total_weight if total_weight > 0 else 0.0
            return float(np.clip(confidence, 0.0, 1.0))
        except Exception as e:
            logger.error(f"Error calculating ensemble confidence: {e}")
            return 0.0

    def classify_confidence(self, score: float) -> str:
        """
        Classify confidence level

        Args:
            score: Confidence score (0.0 - 1.0)

        Returns:
            Confidence level: HIGH, MEDIUM, LOW
        """
        if score >= CONFIDENCE_THRESHOLD_HIGH:
            return "HIGH"
        elif score >= CONFIDENCE_THRESHOLD_MEDIUM:
            return "MEDIUM"
        else:
            return "LOW"

    def calculate_retrieval_confidence(self, retrieved_results: List[Dict]) -> float:
        """
        Calculate confidence based on retrieval quality

        Args:
            retrieved_results: List of results from vector search

        Returns:
            Confidence score based on retrieval scores
        """
        try:
            if not retrieved_results:
                return 0.0

            scores = [float(result.get('score', 0.0)) for result in retrieved_results]
            # Average the top scores
            confidence = np.mean(scores[:5])  # Top 5 results
            return float(np.clip(confidence, 0.0, 1.0))
        except Exception as e:
            logger.error(f"Error calculating retrieval confidence: {e}")
            return 0.0

    def calculate_consistency_confidence(self, previous_predictions: List[Dict]) -> float:
        """
        Calculate confidence based on consistency across similar past predictions

        Args:
            previous_predictions: List of past predictions for similar code

        Returns:
            Consistency-based confidence score
        """
        try:
            if not previous_predictions or len(previous_predictions) < 2:
                return 0.5  # Default confidence if insufficient history

            labels = [p.get('label', '') for p in previous_predictions]
            confidences = [p.get('confidence', 0.0) for p in previous_predictions]

            # Check label consistency
            most_common_label = max(set(labels), key=labels.count)
            consistency = labels.count(most_common_label) / len(labels)

            # Weight by average confidence
            avg_confidence = np.mean(confidences)

            combined = (consistency + avg_confidence) / 2
            return float(np.clip(combined, 0.0, 1.0))
        except Exception as e:
            logger.error(f"Error calculating consistency confidence: {e}")
            return 0.5

    def record_prediction(self, code_id: str, prediction: Dict[str, Any]):
        """
        Record a prediction for future confidence calculations

        Args:
            code_id: Unique identifier for the code
            prediction: Prediction data including label and confidence
        """
        try:
            if code_id not in self.score_history:
                self.score_history[code_id] = []
            
            self.score_history[code_id].append(prediction)
            logger.debug(f"Recorded prediction for {code_id}")
        except Exception as e:
            logger.error(f"Error recording prediction: {e}")

    def get_prediction_history(self, code_id: str) -> List[Dict]:
        """
        Get prediction history for a code snippet

        Args:
            code_id: Unique identifier for the code

        Returns:
            List of past predictions
        """
        return self.score_history.get(code_id, [])

    def calculate_final_confidence(self, 
                                  similarity_conf: float,
                                  retrieval_conf: float,
                                  consistency_conf: float = None) -> Dict[str, Any]:
        """
        Calculate final confidence with component breakdown

        Args:
            similarity_conf: Similarity-based confidence
            retrieval_conf: Retrieval-based confidence
            consistency_conf: Consistency-based confidence (optional)

        Returns:
            Dictionary with final confidence and component scores
        """
        try:
            if consistency_conf is None:
                consistency_conf = 0.5

            weights = {
                "similarity": 0.4,
                "retrieval": 0.35,
                "consistency": 0.25
            }

            scores = {
                "similarity": similarity_conf,
                "retrieval": retrieval_conf,
                "consistency": consistency_conf
            }

            final_confidence = self.calculate_ensemble_confidence(scores, weights)
            confidence_level = self.classify_confidence(final_confidence)

            return {
                "final_confidence": final_confidence,
                "confidence_level": confidence_level,
                "component_scores": scores,
                "components_used": list(scores.keys())
            }
        except Exception as e:
            logger.error(f"Error calculating final confidence: {e}")
            return {
                "final_confidence": 0.0,
                "confidence_level": "LOW",
                "error": str(e)
            }
