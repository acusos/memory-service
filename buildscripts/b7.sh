mkdir -p app/integration

cat << 'EOF' > app/integration/openwebui.py
import logging
import requests
from fastapi import Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.services.retrieval_service import get_context

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def enrich_prompt(prompt: str, conversation_id: int = None, project: str = None, db: Session = Depends(get_db)) -> str:
    """Retrieve context and prepend to prompt."""
    context = get_context(
        conversation_id=conversation_id,
        project=project,
        question=prompt,
        db=db
    )

    if not any(context.values()):
        return prompt

    context_text = "\n\n--- Relevant Context ---\n"
    if context.get("relevant_memories"):
        context_text += "Memories:\n" + "\n".join([m.get("text", "") for m in context["relevant_memories"][:3]]) + "\n"
    if context.get("outstanding_tasks"):
        context_text += "Tasks:\n" + "\n".join(context["outstanding_tasks"][:5]) + "\n"
    if context.get("architecture"):
        context_text += "Architecture:\n" + "\n".join(context["architecture"][:5]) + "\n"
    if context.get("known_decisions"):
        context_text += "Decisions:\n" + "\n".join(context["known_decisions"][:5]) + "\n"

    return context_text + prompt
EOF

