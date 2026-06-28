cat << 'EOF' > app/api/retrieval.py
from fastapi import APIRouter, Depends
from app.database.session import get_db
from app.services.retrieval_service import get_context
from pydantic import BaseModel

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
EOF

