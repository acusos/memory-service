cat << 'EOF' > app/services/conversation_recorder_service.py
from sqlalchemy.orm import Session
from app.database.models import Conversation, Message
from app.database.schemas import MessageCreate

def create_conversation(db: Session, message: MessageCreate):
    db_message = Message(
        conversation_id=message.conversation_id,
        role=message.role,
        content=message.content,
        model=message.model,
        token_counts=message.token_counts,
        metadata_=message.metadata_,
    )
    db.add(db_message)
    db.commit()
    db.refresh(db_message)
    return db_message

def get_conversation_history(db: Session):
    conversations = db.query(Conversation).all()
    return conversations
EOF

