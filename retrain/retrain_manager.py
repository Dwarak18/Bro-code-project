"""
Retraining Manager: Handles incremental model updates and continuous learning
"""

import logging
from typing import List, Dict, Optional, Any
import pandas as pd
from datetime import datetime
from pathlib import Path
from config.settings import RETRAIN_TRIGGER_THRESHOLD, RETRAIN_BATCH_SIZE, RETRAIN_EPOCHS
from services.embedding_service import EmbeddingService
from services.qdrant_service import QdrantService
from retrain.knowledge_graph import KnowledgeGraph

logger = logging.getLogger(__name__)


class RetrainingManager:
    """Manager for incremental model retraining and updates"""

    def __init__(self, embedding_service: EmbeddingService, 
                 qdrant_service: QdrantService,
                 knowledge_graph: KnowledgeGraph):
        """
        Initialize retraining manager

        Args:
            embedding_service: Service for generating embeddings
            qdrant_service: Service for vector database
            knowledge_graph: Knowledge graph instance
        """
        self.embedding_service = embedding_service
        self.qdrant_service = qdrant_service
        self.knowledge_graph = knowledge_graph
        self.new_samples = []
        self.retrain_log = []
        logger.info("Initialized retraining manager")

    def add_sample(self, code: str, vulnerability_type: str, label: str, 
                  confidence: float, explanation: str = ""):
        """
        Add a new labeled sample for potential retraining

        Args:
            code: Code snippet
            vulnerability_type: Type of vulnerability
            label: Label (malicious/benign)
            confidence: Model confidence in prediction
            explanation: Explanation of the prediction
        """
        try:
            sample = {
                "code": code,
                "vulnerability_type": vulnerability_type,
                "label": label,
                "confidence": confidence,
                "explanation": explanation,
                "timestamp": datetime.now().isoformat(),
                "id": len(self.new_samples)
            }
            self.new_samples.append(sample)
            logger.debug(f"Added sample for retraining: {vulnerability_type}")

            # Check if retraining should be triggered
            if len(self.new_samples) >= RETRAIN_TRIGGER_THRESHOLD:
                self.trigger_retraining()
        except Exception as e:
            logger.error(f"Error adding sample: {e}")

    def trigger_retraining(self) -> bool:
        """
        Trigger retraining when enough new samples are accumulated

        Returns:
            True if retraining completed successfully
        """
        try:
            if len(self.new_samples) < RETRAIN_TRIGGER_THRESHOLD:
                logger.info(f"Insufficient samples for retraining: {len(self.new_samples)}/{RETRAIN_TRIGGER_THRESHOLD}")
                return False

            logger.info(f"Starting retraining with {len(self.new_samples)} new samples")

            # Create training dataset from new samples
            df = pd.DataFrame(self.new_samples)

            # Re-embed new samples
            embeddings = self.embedding_service.embed_batch(df['code'].tolist())

            # Update Qdrant with new embeddings
            self.update_vector_database(df, embeddings)

            # Fine-tune embedding model
            self.embedding_service.fine_tune(
                [(code, label) for code, label in zip(df['code'], df['label'])],
                epochs=RETRAIN_EPOCHS
            )

            # Update knowledge graph with new statistics
            self.update_knowledge_graph(df)

            # Log retraining event
            self.retrain_log.append({
                "timestamp": datetime.now().isoformat(),
                "samples_used": len(self.new_samples),
                "status": "completed"
            })

            # Clear the new samples buffer
            self.new_samples = []

            logger.info("Retraining completed successfully")
            return True
        except Exception as e:
            logger.error(f"Error during retraining: {e}")
            self.retrain_log.append({
                "timestamp": datetime.now().isoformat(),
                "samples_used": len(self.new_samples),
                "status": "failed",
                "error": str(e)
            })
            return False

    def update_vector_database(self, df: pd.DataFrame, embeddings: List[List[float]]):
        """
        Update Qdrant with new embeddings

        Args:
            df: DataFrame with code samples
            embeddings: List of embedding vectors
        """
        try:
            from qdrant_client.models import PointStruct

            points = []
            for idx, (_, row) in enumerate(df.iterrows()):
                point = PointStruct(
                    id=hash(row['code']) % (10 ** 8),  # Use hash of code as ID
                    vector=embeddings[idx].tolist(),
                    payload={
                        "code": row['code'],
                        "vulnerability_type": row['vulnerability_type'],
                        "label": row['label'],
                        "confidence": float(row['confidence']),
                        "explanation": row.get('explanation', ''),
                        "timestamp": row.get('timestamp', datetime.now().isoformat())
                    }
                )
                points.append(point)

            self.qdrant_service.upsert_points("vulnerabilities", points)
            logger.info(f"Updated {len(points)} points in Qdrant")
        except Exception as e:
            logger.error(f"Error updating vector database: {e}")

    def update_knowledge_graph(self, df: pd.DataFrame):
        """
        Update knowledge graph with new statistics

        Args:
            df: DataFrame with code samples
        """
        try:
            for _, row in df.iterrows():
                vuln_type = row['vulnerability_type']
                confidence = row['confidence']
                
                # Extract risk level from label or confidence
                risk_level = "HIGH" if confidence > 0.75 else ("MEDIUM" if confidence > 0.5 else "LOW")

                self.knowledge_graph.update_node_statistics(vuln_type, confidence, risk_level)

            logger.info("Updated knowledge graph statistics")
        except Exception as e:
            logger.error(f"Error updating knowledge graph: {e}")

    def get_retraining_status(self) -> Dict[str, Any]:
        """
        Get current retraining status and statistics

        Returns:
            Dictionary with status information
        """
        try:
            return {
                "pending_samples": len(self.new_samples),
                "retrain_threshold": RETRAIN_TRIGGER_THRESHOLD,
                "ready_for_retraining": len(self.new_samples) >= RETRAIN_TRIGGER_THRESHOLD,
                "last_retraining": self.retrain_log[-1] if self.retrain_log else None,
                "total_retrain_events": len(self.retrain_log)
            }
        except Exception as e:
            logger.error(f"Error getting retraining status: {e}")
            return {}

    def export_new_samples(self, filepath: str):
        """
        Export new samples to CSV for manual review

        Args:
            filepath: Path to save CSV file
        """
        try:
            df = pd.DataFrame(self.new_samples)
            df.to_csv(filepath, index=False)
            logger.info(f"Exported {len(self.new_samples)} samples to {filepath}")
        except Exception as e:
            logger.error(f"Error exporting samples: {e}")

    def import_labeled_data(self, filepath: str):
        """
        Import labeled data from CSV for retraining

        Args:
            filepath: Path to CSV file
        """
        try:
            df = pd.read_csv(filepath)
            for _, row in df.iterrows():
                self.add_sample(
                    code=row['code'],
                    vulnerability_type=row['vulnerability_type'],
                    label=row['label'],
                    confidence=float(row.get('confidence', 0.5)),
                    explanation=row.get('explanation', '')
                )
            logger.info(f"Imported {len(df)} samples from {filepath}")
        except Exception as e:
            logger.error(f"Error importing labeled data: {e}")

    def get_retraining_log(self) -> List[Dict]:
        """
        Get log of all retraining events

        Returns:
            List of retraining event logs
        """
        return self.retrain_log
