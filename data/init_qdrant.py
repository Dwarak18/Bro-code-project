"""
Initialization script: Populate Qdrant with initial training data
"""

import sys
from pathlib import Path
import logging

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.dataset_loader import create_sample_dataset, load_dataset
from services.embedding_service import EmbeddingService
from services.qdrant_service import QdrantService
from qdrant_client.models import PointStruct
from config.settings import QDRANT_COLLECTION

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def initialize_qdrant():
    """Initialize Qdrant collection with training data"""
    try:
        # Create sample dataset if it doesn't exist
        dataset_path = "data/payload_dataset.csv"
        if not Path(dataset_path).exists():
            logger.info("Creating sample dataset...")
            create_sample_dataset(dataset_path)

        # Load dataset
        df = load_dataset(dataset_path)
        logger.info(f"Loaded {len(df)} samples")

        # Initialize services
        embedding_service = EmbeddingService()
        qdrant_service = QdrantService()

        # Create collection
        if qdrant_service.collection_exists(QDRANT_COLLECTION):
            logger.info(f"Collection {QDRANT_COLLECTION} already exists")
            # Optionally delete and recreate
            # qdrant_service.delete_collection(QDRANT_COLLECTION)
        else:
            logger.info(f"Creating collection {QDRANT_COLLECTION}...")
            qdrant_service.create_collection(QDRANT_COLLECTION)

        # Generate embeddings
        logger.info("Generating embeddings...")
        embeddings = embedding_service.embed_batch(df['code'].tolist())

        # Prepare points for Qdrant
        points = []
        for idx, (_, row) in enumerate(df.iterrows()):
            point = PointStruct(
                id=int(row['id']),
                vector=embeddings[idx].tolist(),
                payload={
                    "code": row['code'],
                    "vulnerability_type": row['vulnerability_type'],
                    "label": row['label'],
                    "description": row.get('description', ''),
                    "language": row.get('language', 'python')
                }
            )
            points.append(point)

        # Upsert to Qdrant
        logger.info("Uploading embeddings to Qdrant...")
        qdrant_service.upsert_points(QDRANT_COLLECTION, points)

        # Verify
        info = qdrant_service.get_collection_info(QDRANT_COLLECTION)
        logger.info(f"Collection info: {info}")

        logger.info("Initialization completed successfully!")
        return True

    except Exception as e:
        logger.error(f"Initialization failed: {e}")
        return False


if __name__ == "__main__":
    initialize_qdrant()
