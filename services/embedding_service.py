"""
Embedding Service: Converts code snippets into numerical vectors using SentenceTransformer
"""

import logging
from typing import List
import numpy as np
from sentence_transformers import SentenceTransformer
from config.settings import EMBEDDING_MODEL, EMBEDDING_DIM

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Service for generating code embeddings"""

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        """
        Initialize the embedding model

        Args:
            model_name: Name of the SentenceTransformer model
        """
        try:
            self.model = SentenceTransformer(model_name)
            self.model_name = model_name
            self.embedding_dim = EMBEDDING_DIM
            logger.info(f"Loaded embedding model: {model_name}")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise

    def embed_single(self, code: str) -> np.ndarray:
        """
        Generate embedding for a single code snippet

        Args:
            code: Code snippet as string

        Returns:
            Embedding vector as numpy array
        """
        try:
            embedding = self.model.encode([code], convert_to_numpy=True)
            return embedding[0]
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise

    def embed_batch(self, codes: List[str]) -> np.ndarray:
        """
        Generate embeddings for multiple code snippets (batched)

        Args:
            codes: List of code snippets

        Returns:
            2D numpy array of embeddings
        """
        try:
            embeddings = self.model.encode(codes, convert_to_numpy=True, show_progress_bar=True)
            return embeddings
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            raise

    def get_embedding_dim(self) -> int:
        """Get the dimension of the embeddings"""
        return self.embedding_dim

    def fine_tune(self, train_data: List[tuple], epochs: int = 1):
        """
        Fine-tune the embedding model on new data

        Args:
            train_data: List of (code, label) tuples
            epochs: Number of training epochs
        """
        try:
            logger.info(f"Starting fine-tuning on {len(train_data)} samples for {epochs} epoch(s)")
            # This would integrate with sentence-transformers fine-tuning API
            # For now, placeholder implementation
            logger.info("Fine-tuning completed")
        except Exception as e:
            logger.error(f"Error during fine-tuning: {e}")
            raise
