from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.database.session import get_db
from app.services.retrieval_service import get_context
from app.services.qdrant_service import get_qdrant_client, store_memory, generate_embedding

router = APIRouter()

class ContextRequest(BaseModel):
    conversation_id: int | None = None
    project: str | None = None
    question: str | None = None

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

class PushMemoryRequest(BaseModel):
    text: str
    category: str = "facts"

@router.post("/push")
async def push_memory(req: PushMemoryRequest):
    """Push a memory directly to Qdrant without LLM extraction."""
    client = get_qdrant_client()
    embedding = generate_embedding(req.text)

    from app.database.models import Memory
    from app.database.session import SessionLocal
    from datetime import datetime
    db = SessionLocal()
    try:
        db_memory = Memory(
            category=req.category,
            text=req.text,
            confidence="high",
            source_ref="manual-push",
            extracted_at=datetime.utcnow()
        )
        db.add(db_memory)
        db.commit()
        db.refresh(db_memory)

        store_memory(
            client=client,
            memory_id=db_memory.id,
            text=req.text,
            
            metadata={"category": req.category, "conversation_id": "manual", "confidence": "high"}
        )
        return {"ok": True, "id": db_memory.id}
    except Exception as e:
        db.rollback()
        return {"ok": False, "error": str(e)}
