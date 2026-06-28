import pytest
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient
from datetime import datetime

from app.main import app
from app.database.schemas import Message

# Create test client
client = TestClient(app)

class TestConversationRecorderAPI:
    """Test conversation recorder API endpoints."""
    
    @patch('app.api.conversation_recorder.create_conversation')
    def test_record_message_success(self, mock_create):
        """Test recording a message successfully."""
        mock_message = Mock(spec=Message)
        mock_message.id = 1
        mock_message.conversation_id = "conv_123"
        mock_message.role = "user"
        mock_message.content = "Hello"
        mock_message.model = "gpt-3.5-turbo"
        mock_message.token_counts = 10
        mock_message.metadata_ = {}
        mock_message.timestamp = datetime.now()
        mock_create.return_value = mock_message
        
        response = client.post(
            "/api/record",
            json={
                "conversation_id": "conv_123",
                "role": "user",
                "content": "Hello",
                "model": "gpt-3.5-turbo",
                "token_counts": 10,
                "metadata_": {}
            }
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["conversation_id"] == "conv_123"
        assert data["role"] == "user"
    
    def test_record_message_invalid_data(self):
        """Test recording a message with invalid data."""
        response = client.post(
            "/api/record",
            json={
                "conversation_id": "conv_123",
                "role": "user",
                # Missing required field: content
            }
        )
        
        assert response.status_code == 422  # Validation error
    
    @patch('app.api.conversation_recorder.get_conversation_history')
    def test_get_history_success(self, mock_get_history):
        """Test getting conversation history."""
        mock_messages = [
            Mock(spec=Message, id=1, conversation_id="conv_123", role="user",
                 content="Hello", model="gpt-3.5-turbo", token_counts=10,
                 metadata_={}, timestamp=datetime.now())
        ]
        mock_get_history.return_value = mock_messages
        
        response = client.get("/api/history")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["content"] == "Hello"
    
    def test_health_check(self):
        """Test health check endpoint."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"

class TestRetrievalAPI:
    """Test retrieval API endpoints."""
    
    @patch('app.api.retrieval.get_context')
    def test_retrieve_context_with_question(self, mock_get_context):
        """Test retrieving context with a question."""
        mock_context = {
            "relevant_memories": [{"text": "Memory 1"}],
            "outstanding_tasks": [],
            "architecture": [],
            "recent_work": [],
            "known_decisions": []
        }
        mock_get_context.return_value = mock_context
        
        response = client.get("/api/context?question=What is Python?")
        
        assert response.status_code == 200
        data = response.json()
        assert data["relevant_memories"] == [{"text": "Memory 1"}]
    
    @patch('app.api.retrieval.get_context')
    def test_retrieve_context_with_conversation_id(self, mock_get_context):
        """Test retrieving context with conversation ID."""
        mock_context = {
            "relevant_memories": [],
            "outstanding_tasks": [],
            "architecture": [],
            "recent_work": [{"role": "user", "content": "Test"}],
            "known_decisions": []
        }
        mock_get_context.return_value = mock_context
        
        response = client.get("/api/context?conversation_id=123")
        
        assert response.status_code == 200
        data = response.json()
        assert data["recent_work"] == [{"role": "user", "content": "Test"}]
    
    @patch('app.api.retrieval.get_context')
    def test_retrieve_context_with_project(self, mock_get_context):
        """Test retrieving context with project parameter."""
        mock_context = {
            "relevant_memories": [],
            "outstanding_tasks": [],
            "architecture": [{"text": "Microservices"}],
            "recent_work": [],
            "known_decisions": []
        }
        mock_get_context.return_value = mock_context
        
        response = client.get("/api/context?project=myproject")
        
        assert response.status_code == 200
        data = response.json()
        assert data["architecture"] == [{"text": "Microservices"}]
    
    @patch('app.api.retrieval.get_context')
    def test_retrieve_context_with_all_params(self, mock_get_context):
        """Test retrieving context with all parameters."""
        mock_context = {
            "relevant_memories": [{"text": "Memory"}],
            "outstanding_tasks": ["Task 1"],
            "architecture": ["Arch 1"],
            "recent_work": [{"role": "user", "content": "Work"}],
            "known_decisions": ["Decision 1"]
        }
        mock_get_context.return_value = mock_context
        
        response = client.get("/api/context?conversation_id=123&project=myproject&question=What?")
        
        assert response.status_code == 200
        data = response.json()
        assert data["relevant_memories"] == [{"text": "Memory"}]
        assert data["outstanding_tasks"] == ["Task 1"]
    
    @patch('app.api.retrieval.get_context')
    def test_retrieve_context_no_params(self, mock_get_context):
        """Test retrieving context with no parameters."""
        mock_context = {
            "relevant_memories": [],
            "outstanding_tasks": [],
            "architecture": [],
            "recent_work": [],
            "known_decisions": []
        }
        mock_get_context.return_value = mock_context
        
        response = client.get("/api/context")
        
        assert response.status_code == 200
        data = response.json()
        assert data["relevant_memories"] == []

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
