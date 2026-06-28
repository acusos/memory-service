from pydantic import BaseModel, Field
from datetime import datetime
from typing import List

class MessageCreate(BaseModel):
    conversation_id: int
    role: str
    content: str
    model: str
    token_counts: int
    metadata_: dict = Field(default_factory=dict)

class Message(MessageCreate):
    id: int
    timestamp: datetime

    class Config:
        orm_mode = True

class ConversationBase(BaseModel):
    session_id: str

class Conversation(ConversationBase):
    id: int
    timestamp: datetime
    messages: List[Message]

    class Config:
        orm_mode = True
