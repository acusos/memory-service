from sqlalchemy import Column, Integer, String, DateTime, JSON, Text
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(String, index=True)
    role = Column(String, index=True)
    content = Column(Text)
    model = Column(String, index=True)
    token_counts = Column(Integer)
    metadata_ = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)

class Memory(Base):
    __tablename__ = "memories"

    id = Column(Integer, primary_key=True, index=True)
    category = Column(String, index=True)
    text = Column(Text, index=True)
    confidence = Column(String)
    source_ref = Column(String, index=True)
    extracted_at = Column(DateTime, default=datetime.utcnow)
    metadata_ = Column(JSON)
