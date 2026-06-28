cat << 'EOF' > app/api/conversation_recorder.py
from fastapi import APIRouter, HTTPException, Depends
from app.database.session import get_db
from app.database.schemas import MessageCreate, Message, Conversation
from app.services.conversation_recorder_service import create_conversation, get_conversation_history
from sqlalchemy.orm import Session

router = APIRouter()

@router.post("/record", response_model=Message)
def record_message(message: MessageCreate, db: Session = Depends(get_db)):
    db_message = create_conversation(db=db, message=message)
    return db_message

@router.get("/history", response_model=list[Conversation])
def get_history(db: Session = Depends(get_db)):
    history = get_conversation_history(db=db)
    return history

@router.get("/health", response_model=dict)
def health_check():
    return {"status": "ok"}
EOF

