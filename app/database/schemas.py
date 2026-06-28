from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional, Any

class MessageCreate(BaseModel):
    conversation_id: str
    role: str
    content: str
    model: str
    token_counts: int = 0
    metadata_: dict = Field(default_factory=dict)

class Message(MessageCreate):
    id: int
    timestamp: datetime

    model_config = {"from_attributes": True}

class MemoryCreate(BaseModel):
    category: str
    text: str
    confidence: Optional[str] = "medium"
    source_ref: Optional[str] = None
    metadata_: Optional[dict] = Field(default_factory=dict)

class Memory(MemoryCreate):
    id: int
    extracted_at: datetime

    model_config = {"from_attributes": True}
