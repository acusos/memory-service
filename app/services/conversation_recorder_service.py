from sqlalchemy.orm import Session
from app.database.models import Message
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
    messages = db.query(Message).all()
    return messages
