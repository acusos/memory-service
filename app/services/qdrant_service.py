import logging
from qdrant_client import QdrantClient
from qdrant_client.http import models as qdrant_models
import httpx
from app.database.session import get_db
from sqlalchemy.orm import Session

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

QDRANT_HOST = "192.168.20.116"
QDRANT_PORT = 6333
COLLECTION_NAME = "memory"
EMBEDDING_ENDPOINT = "http://192.168.20.112:11434/api/embeddings"
EMBEDDING_MODEL = "nomic-embed-text"
EMBEDDING_DIM = 768

def get_qdrant_client():
    """Get Qdrant client instance."""
    return QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

def ensure_collection(client: QdrantClient):
    """Ensure the Qdrant collection exists."""
    collections = client.get_collections()
    if COLLECTION_NAME not in [c.name for c in collections.collections]:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=qdrant_models.VectorParams(
                size=EMBEDDING_DIM,
                distance=qdrant_models.Distance.COSINE
            )
        )
        logger.info(f"Created collection {COLLECTION_NAME}")

def generate_embedding(text: str) -> list[float]:
    """Generate embedding using Ollama's embedding endpoint."""
    payload = {"model": EMBEDDING_MODEL, "prompt": text}
    response = httpx.post(EMBEDDING_ENDPOINT, json=payload, timeout=30)
    response.raise_for_status()
    data = response.json()
    return data["embedding"]

def store_memory(client: QdrantClient, memory_id: int, text: str, metadata: dict):
    """Store a memory in Qdrant with embedding."""
    embedding = generate_embedding(text)
    # Include text in the payload
    payload = {"text": text}
    payload.update(metadata)
    point = qdrant_models.PointStruct(
        id=memory_id,
        vector=embedding,
        payload=payload
    )
    client.upsert(
        collection_name=COLLECTION_NAME,
        points=[point]
    )

def search_memories(client: QdrantClient, query: str, limit: int = 5) -> list[dict]:
    """Search for relevant memories."""
    embedding = generate_embedding(query)
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=embedding,
        limit=limit
    )
    return [r.payload for r in results.points]

def deduplicate_memories(client: QdrantClient, threshold: float = 0.95):
    """Deduplicate memories based on embedding similarity."""
    pass
