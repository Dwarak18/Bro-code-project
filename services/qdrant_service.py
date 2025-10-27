"""
Qdrant Service: Vector database operations for storing and retrieving code embeddings
"""

import logging
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from config.settings import QDRANT_HOST, QDRANT_PORT, QDRANT_COLLECTION, EMBEDDING_DIM

logger = logging.getLogger(__name__)


class QdrantService:
    """Service for managing vector database operations with Qdrant"""

    def __init__(self, host: str = QDRANT_HOST, port: int = QDRANT_PORT):
        """
        Initialize Qdrant client

        Args:
            host: Qdrant server host
            port: Qdrant server port
        """
        try:
            self.client = QdrantClient(host=host, port=port)
            self.host = host
            self.port = port
            logger.info(f"Connected to Qdrant at {host}:{port}")
        except Exception as e:
            logger.error(f"Failed to connect to Qdrant: {e}")
            raise

    def create_collection(self, collection_name: str = QDRANT_COLLECTION, 
                         vector_size: int = EMBEDDING_DIM,
                         distance_metric: str = "Cosine") -> bool:
        """
        Create a new collection in Qdrant

        Args:
            collection_name: Name of the collection
            vector_size: Dimension of the vectors
            distance_metric: Distance metric (Cosine, Euclidean, Manhattan)

        Returns:
            True if successful
        """
        try:
            self.client.recreate_collection(
                collection_name=collection_name,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=Distance.COSINE if distance_metric == "Cosine" else Distance.EUCLID
                )
            )
            logger.info(f"Created collection: {collection_name}")
            return True
        except Exception as e:
            logger.error(f"Error creating collection: {e}")
            return False

    def upsert_points(self, collection_name: str, points: List[PointStruct]) -> bool:
        """
        Upsert points (insert or update) into the collection

        Args:
            collection_name: Name of the collection
            points: List of PointStruct objects

        Returns:
            True if successful
        """
        try:
            self.client.upsert(
                collection_name=collection_name,
                points=points
            )
            logger.info(f"Upserted {len(points)} points to {collection_name}")
            return True
        except Exception as e:
            logger.error(f"Error upserting points: {e}")
            return False

    def search(self, collection_name: str, query_vector: List[float], 
               limit: int = 5, score_threshold: float = 0.0) -> List[Dict[str, Any]]:
        """
        Search for similar vectors in the collection

        Args:
            collection_name: Name of the collection
            query_vector: Query embedding vector
            limit: Number of results to return
            score_threshold: Minimum similarity score

        Returns:
            List of search results with payloads
        """
        try:
            results = self.client.search(
                collection_name=collection_name,
                query_vector=query_vector,
                limit=limit,
                score_threshold=score_threshold
            )
            
            formatted_results = []
            for hit in results:
                formatted_results.append({
                    "id": hit.id,
                    "score": hit.score,
                    "payload": hit.payload
                })
            
            logger.debug(f"Search returned {len(formatted_results)} results")
            return formatted_results
        except Exception as e:
            logger.error(f"Error searching collection: {e}")
            return []

    def delete_collection(self, collection_name: str) -> bool:
        """
        Delete a collection

        Args:
            collection_name: Name of the collection

        Returns:
            True if successful
        """
        try:
            self.client.delete_collection(collection_name=collection_name)
            logger.info(f"Deleted collection: {collection_name}")
            return True
        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
            return False

    def collection_exists(self, collection_name: str) -> bool:
        """
        Check if a collection exists

        Args:
            collection_name: Name of the collection

        Returns:
            True if collection exists
        """
        try:
            collections = self.client.get_collections()
            return any(col.name == collection_name for col in collections.collections)
        except Exception as e:
            logger.error(f"Error checking collection existence: {e}")
            return False

    def get_collection_info(self, collection_name: str) -> Optional[Dict]:
        """
        Get information about a collection

        Args:
            collection_name: Name of the collection

        Returns:
            Collection info or None if error
        """
        try:
            info = self.client.get_collection(collection_name=collection_name)
            return {
                "name": info.config.params.collection_name if hasattr(info.config.params, 'collection_name') else collection_name,
                "vectors_count": info.points_count,
                "vector_size": info.config.params.vectors.size if hasattr(info.config.params, 'vectors') else None
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {e}")
            return None

    def batch_search(self, collection_name: str, query_vectors: List[List[float]], 
                    limit: int = 5) -> List[List[Dict]]:
        """
        Perform batch searches

        Args:
            collection_name: Name of the collection
            query_vectors: List of query vectors
            limit: Number of results per query

        Returns:
            List of search result lists
        """
        results = []
        for query_vector in query_vectors:
            result = self.search(collection_name, query_vector, limit)
            results.append(result)
        return results
