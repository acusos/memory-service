#!/bin/bash

# Navigate to the project directory
cd /data/projects/memory-service || exit

# Create necessary directories
mkdir -p app/api
mkdir -p app/database
mkdir -p app/models
mkdir -p app/schemas
mkdir -p app/services
mkdir -p app/workers
mkdir -p config
mkdir -p docker
mkdir -p scripts
mkdir -p tests

# Create app/api/conversation_recorder.py
cat << 'EOF' > app/api/conversation_recorder.py
from fastapi import APIRouter, HTTPException, Depends
from app.database.session import get_db
from app.schemas.conversation import ConversationCreate, Conversation, MessageCreate, Message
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

# Create app/database/models.py
cat << 'EOF' > app/database/models.py
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from app.database.session import Base
from datetime import datetime

class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    messages = relationship("Message", back_populates="conversation")

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), index=True)
    role = Column(String, index=True)
    content = Column(String, text=True)
    model = Column(String, index=True)
    token_counts = Column(Integer)
    metadata_ = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("Conversation", back_populates="messages")
EOF

# Create app/database/schemas.py
cat << 'EOF' > app/database/schemas.py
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
EOF

# Create app/database/session.py
cat << 'EOF' > app/database/session.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.models import Base

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
EOF

# Create app/services/conversation_recorder_service.py
cat << 'EOF' > app/services/conversation_recorder_service.py
from sqlalchemy.orm import Session
from app.database.models import Conversation, Message
from app.schemas.conversation import MessageCreate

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

# Create app/main.py
cat << 'EOF' > app/main.py
from fastapi import FastAPI
from app.api.conversation_recorder import router
from app.database.session import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(router, prefix="/api", tags=["conversation"])
EOF

# Create requirements.txt
cat << 'EOF' > requirements.txt
fastapi
uvicorn
sqlalchemy
pydantic
python-dotenv
EOF

# Create README.md
cat << 'EOF' > README.md
# AI Memory Service (AMS)

## Overview
AI Memory Service (AMS) is a production-ready microservice designed to provide persistent memory for Open WebUI and future AI agents.

## Directory Structure
- app/: Contains the main application code.
- tests/: Contains the unit and integration tests.
- docker/: Contains the Dockerfile.
- config/: Contains configuration files.
- requirements.txt: Lists all the Python dependencies.
- compose.yml: Defines the Docker Compose configuration.

## Development
To start the service locally, run:
docker-compose up --build

## Testing
To run the tests, execute:
docker-compose exec web pytest
EOF

# Create docker/Dockerfile
cat << 'EOF' > docker/Dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
EOF

# Create tests/test_conversation_recorder.py
cat << 'EOF' > tests/test_conversation_recorder.py
from fastapi.testclient import TestClient
from app.main import app
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.session import Base
from app.database.models import Message, Conversation

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

client = TestClient(app)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

def test_create_message():
    response = client.post(
        "/api/record",
        json={
            "conversation_id": 1,
            "role": "user",
            "content": "Hello!",
            "model": "llama.cpp",
            "token_counts": 5,
            "metadata_": {}
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["role"] == "user"
    assert data["content"] == "Hello!"
    assert data["model"] == "llama.cpp"
    assert data["token_counts"] == 5

def test_get_history():
    response = client.get("/api/history")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
EOF

# Create config/.env
mkdir -p config
touch config/.env

# Create compose.yml
cat << 'EOF' > compose.yml
version: '3.8'

services:
  web:
    build:
      context: .
      dockerfile: docker/Dockerfile
    ports:
      - "8000:8000"
    volumes:
      - .:/app
    environment:
      - PYTHONPATH=/app
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
EOF

