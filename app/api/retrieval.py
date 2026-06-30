from fastapi import APIRouter, Depends
from app.database.session import get_db
from app.services.retrieval_service import get_context
from app.services.qdrant_service import search_memories, get_qdrant_client, store_memory, ensure_collection
from pydantic import BaseModel
import time

router = APIRouter()

class ContextRequest(BaseModel):
    conversation_id: int | None = None
    project: str | None = None
    question: str | None = None

class SearchRequest(BaseModel):
    query: str
    limit: int = 5

class StoreRequest(BaseModel):
    text: str
    tags: list[str] = []

@router.get("/context")
def retrieve_context(
    conversation_id: int | None = None,
    project: str | None = None,
    question: str | None = None,
    db = Depends(get_db)
):
    return get_context(
        conversation_id=conversation_id,
        project=project,
        question=question,
        db=db
    )

@router.post("/search")
def search(req: SearchRequest):
    client = get_qdrant_client()
    ensure_collection(client)
    results = search_memories(client, req.query, limit=req.limit)
    return [{"content": r.get("text", ""), **r} for r in results]

@router.post("/store")
def store(req: StoreRequest):
    client = get_qdrant_client()
    ensure_collection(client)
    memory_id = int(time.time() * 1000) % (2**63)
    metadata = {"text": req.text, "tags": req.tags, "timestamp": time.time()}
    store_memory(client, memory_id, req.text, metadata)
    return {"status": "stored", "id": memory_id}
