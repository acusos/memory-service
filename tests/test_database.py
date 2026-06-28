import pytest
from datetime import datetime
from pydantic import BaseModel

from app.database.models import Base, Message, Memory
from app.database.schemas import (
    MessageCreate,
    Message as MessageSchema,
    MemoryCreate,
    Memory as MemorySchema,
)

class TestMessageModel:
    """Test Message SQLAlchemy model."""
    
    def test_message_has_required_columns(self):
        """Test that Message model has all required columns."""
        assert hasattr(Message, "id")
        assert hasattr(Message, "conversation_id")
        assert hasattr(Message, "role")
        assert hasattr(Message, "content")
        assert hasattr(Message, "model")
        assert hasattr(Message, "token_counts")
        assert hasattr(Message, "metadata_")
        assert hasattr(Message, "timestamp")
    
    def test_message_tablename(self):
        """Test Message table name."""
        assert Message.__tablename__ == "messages"

class TestMemoryModel:
    """Test Memory SQLAlchemy model."""
    
    def test_memory_has_required_columns(self):
        """Test that Memory model has all required columns."""
        assert hasattr(Memory, "id")
        assert hasattr(Memory, "category")
        assert hasattr(Memory, "text")
        assert hasattr(Memory, "confidence")
        assert hasattr(Memory, "source_ref")
        assert hasattr(Memory, "extracted_at")
        assert hasattr(Memory, "metadata_")
    
    def test_memory_tablename(self):
        """Test Memory table name."""
        assert Memory.__tablename__ == "memories"

class TestMessageCreateSchema:
    """Test MessageCreate Pydantic schema."""
    
    def test_message_create_required_fields(self):
        """Test MessageCreate with required fields."""
        message = MessageCreate(
            conversation_id="conv_123",
            role="user",
            content="Hello",
            model="gpt-3.5-turbo"
        )
        
        assert message.conversation_id == "conv_123"
        assert message.role == "user"
        assert message.content == "Hello"
        assert message.model == "gpt-3.5-turbo"
        assert message.token_counts == 0  # default
        assert message.metadata_ == {}  # default
    
    def test_message_create_all_fields(self):
        """Test MessageCreate with all fields."""
        message = MessageCreate(
            conversation_id="conv_456",
            role="assistant",
            content="Hi there",
            model="gpt-4",
            token_counts=25,
            metadata_={"key": "value"}
        )
        
        assert message.token_counts == 25
        assert message.metadata_ == {"key": "value"}
    
    def test_message_create_missing_required_field(self):
        """Test MessageCreate fails without required field."""
        with pytest.raises(Exception):  # Pydantic ValidationError
            MessageCreate(
                conversation_id="conv_789",
                role="user",
                # Missing: content, model
            )
    
    def test_message_create_token_counts_default(self):
        """Test MessageCreate token_counts default value."""
        message = MessageCreate(
            conversation_id="conv_123",
            role="user",
            content="Hello",
            model="gpt-3.5-turbo"
        )
        
        assert message.token_counts == 0

class TestMessageSchema:
    """Test Message Pydantic schema (extends MessageCreate)."""
    
    def test_message_schema_has_id(self):
        """Test Message schema includes id field."""
        assert "id" in MessageSchema.model_fields
    
    def test_message_schema_has_timestamp(self):
        """Test Message schema includes timestamp field."""
        assert "timestamp" in MessageSchema.model_fields
    
    def test_message_schema_from_dict(self):
        """Test creating Message schema from dictionary."""
        data = {
            "id": 1,
            "conversation_id": "conv_123",
            "role": "user",
            "content": "Hello",
            "model": "gpt-3.5-turbo",
            "token_counts": 10,
            "metadata_": {},
            "timestamp": datetime(2024, 1, 1, 10, 0, 0)
        }
        
        message = MessageSchema(**data)
        
        assert message.id == 1
        assert message.timestamp.year == 2024
    
    def test_message_schema_from_attributes_true(self):
        """Test Message schema model_config from_attributes."""
        assert MessageSchema.model_config["from_attributes"] == True

class TestMemoryCreateSchema:
    """Test MemoryCreate Pydantic schema."""
    
    def test_memory_create_required_fields(self):
        """Test MemoryCreate with required fields."""
        memory = MemoryCreate(
            category="preference",
            text="User prefers dark mode"
        )
        
        assert memory.category == "preference"
        assert memory.text == "User prefers dark mode"
        assert memory.confidence == "medium"  # default
        assert memory.source_ref is None  # default
        assert memory.metadata_ == {}  # default
    
    def test_memory_create_all_fields(self):
        """Test MemoryCreate with all fields."""
        memory = MemoryCreate(
            category="fact",
            text="Python is popular",
            confidence="high",
            source_ref="conv_123",
            metadata_={"source": "user_input"}
        )
        
        assert memory.confidence == "high"
        assert memory.source_ref == "conv_123"
        assert memory.metadata_ == {"source": "user_input"}
    
    def test_memory_create_missing_required_field(self):
        """Test MemoryCreate fails without required field."""
        with pytest.raises(Exception):  # Pydantic ValidationError
            MemoryCreate(
                text="Some text"
                # Missing: category
            )

class TestMemorySchema:
    """Test Memory Pydantic schema (extends MemoryCreate)."""
    
    def test_memory_schema_has_id(self):
        """Test Memory schema includes id field."""
        assert "id" in MemorySchema.model_fields
    
    def test_memory_schema_has_extracted_at(self):
        """Test Memory schema includes extracted_at field."""
        assert "extracted_at" in MemorySchema.model_fields
    
    def test_memory_schema_from_dict(self):
        """Test creating Memory schema from dictionary."""
        data = {
            "id": 1,
            "category": "preference",
            "text": "User likes dark mode",
            "confidence": "medium",
            "source_ref": "conv_123",
            "metadata_": {},
            "extracted_at": datetime(2024, 1, 1, 10, 0, 0)
        }
        
        memory = MemorySchema(**data)
        
        assert memory.id == 1
        assert memory.extracted_at.year == 2024
    
    def test_memory_schema_from_attributes_true(self):
        """Test Memory schema model_config from_attributes."""
        assert MemorySchema.model_config["from_attributes"] == True

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
