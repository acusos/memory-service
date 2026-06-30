import logging
import time
from qdrant_client import QdrantClient
from qdrant_client.http import models as qdrant_models
from app.database.session import get_db
from sqlalchemy.orm import Session

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

QDRANT_HOST = "qdrant"
QDRANT_PORT = 6333
COLLECTION_NAME = "memories"

_embedding_model = None

def _get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer
        logger.info("Loading embedding model...")
        _embedding_model = SentenceTransformer("BAAI/bge-small-en-v1.5")
        logger.info("Embedding model loaded")
    return _embedding_model

def get_qdrant_client():
    return QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

def ensure_collection(client: QdrantClient):
    collections = client.get_collections()
    if COLLECTION_NAME not in [c.name for c in collections.collections]:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=qdrant_models.VectorParams(
                size=384,
                distance=qdrant_models.Distance.COSINE
            )
        )
        logger.info(f"Created collection {COLLECTION_NAME}")

def generate_embedding(text: str) -> list[float]:
    model = _get_embedding_model()
    embedding = model.encode(text).tolist()
    return embedding

def store_memory(client: QdrantClient, memory_id: int, text: str, metadata: dict):
    embedding = generate_embedding(text)
    point = qdrant_models.PointStruct(
        id=memory_id,
        vector=embedding,
        payload=metadata
    )
    client.upsert(
        collection_name=COLLECTION_NAME,
        points=[point]
    )

def search_memories(client: QdrantClient, query: str, limit: int = 5) -> list[dict]:
    embedding = generate_embedding(query)
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=embedding,
        limit=limit,
    )
    return [r.payload for r in results.points]

def deduplicate_memories(client: QdrantClient, threshold: float = 0.95):
    pass
