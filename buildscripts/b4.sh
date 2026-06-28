cat << 'EOF' > app/services/retrieval_service.py
import logging
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.database.models import Message, Conversation
from app.services.qdrant_service import search_memories, get_qdrant_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_context(conversation_id: int | None = None, project: str | None = None, question: str | None = None, db: Session | None = None) -> dict:
    """Retrieve relevant context for a given query."""
    context = {
        "relevant_memories": [],
        "outstanding_tasks": [],
        "architecture": [],
        "recent_work": [],
        "known_decisions": []
    }

    # Search semantic memories if question provided
    if question:
        client = get_qdrant_client()
        memories = search_memories(client, question)
        context["relevant_memories"] = memories

    # Get recent work for conversation
    if conversation_id:
        recent_messages = db.query(Message).filter(
            Message.conversation_id == conversation_id,
            Message.timestamp >= datetime.utcnow() - timedelta(hours=24)
        ).order_by(Message.timestamp.desc()).limit(20).all()
        context["recent_work"] = [{"role": m.role, "content": m.content[:200]} for m in recent_messages]

    return context
EOF

