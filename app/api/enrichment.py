"""
API endpoint for prompt enrichment.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database.session import get_db
from app.services.retrieval_service import get_context

router = APIRouter()

class EnrichRequest(BaseModel):
    prompt: str
    conversation_id: str | None = None

class EnrichResponse(BaseModel):
    enriched_prompt: str
    context_used: bool

@router.post("/enrich")
def enrich(
    request: EnrichRequest,
    db: Session = Depends(get_db),
):
    """Enrich a prompt with relevant memories and context."""
    context = get_context(
        conversation_id=request.conversation_id,
        question=request.prompt,
        db=db
    )

    if not any(context.values()):
        return EnrichResponse(
            enriched_prompt=request.prompt,
            context_used=False
        )

    context_text = "\n\n--- Relevant Context ---\n"

    if context.get("relevant_memories"):
        memories_text = "\n".join(
            [m.get("text", "") for m in context["relevant_memories"][:5]]
        )
        if memories_text:
            context_text += f"Memories:\n{memories_text}\n"

    if context.get("outstanding_tasks"):
        tasks_text = "\n".join(context["outstanding_tasks"][:5])
        if tasks_text:
            context_text += f"Outstanding Tasks:\n{tasks_text}\n"

    if context.get("architecture"):
        arch_text = "\n".join(context["architecture"][:5])
        if arch_text:
            context_text += f"Architecture Notes:\n{arch_text}\n"

    if context.get("known_decisions"):
        decisions_text = "\n".join(context["known_decisions"][:5])
        if decisions_text:
            context_text += f"Known Decisions:\n{decisions_text}\n"

    return EnrichResponse(
        enriched_prompt=context_text + request.prompt,
        context_used=True
    )
