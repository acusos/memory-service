cat << 'EOF' > app/services/qdrant_service.py
import logging
from qdrant_client import QdrantClient
from qdrant_client.http import models as qdrant_models
from openai import OpenAI
from app.database.session import get_db
from sqlalchemy.orm import Session

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

QDRANT_HOST = "localhost"
QDRANT_PORT = 6333
COLLECTION_NAME = "memories"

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
                size=384,  # BGE small model size
                distance=qdrant_models.Distance.COSINE
            )
        )
        logger.info(f"Created collection {COLLECTION_NAME}")

def generate_embedding(text: str) -> list[float]:
    """Generate embedding using OpenAI-compatible endpoint."""
    client = OpenAI(
        base_url="http://localhost:8001/v1",  # LiteLLM endpoint
        api_key="sk-1234567890"  # Placeholder
    )
    response = client.embeddings.create(
        model="bge-small-en",
        input=text
    )
    return response.data[0].embedding

def store_memory(client: QdrantClient, memory_id: int, text: str, metadata: dict):
    """Store a memory in Qdrant with embedding."""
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
    """Search for relevant memories."""
    embedding = generate_embedding(query)
    results = client.search(
        collection_name=COLLECTION_NAME,
        query_vector=embedding,
        limit=limit
    )
    return [r.payload for r in results]

def deduplicate_memories(client: QdrantClient, threshold: float = 0.95):
    """Deduplicate memories based on embedding similarity."""
    # Implementation depends on Qdrant version
    pass
EOF

