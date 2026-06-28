import pytest
from unittest.mock import Mock
from datetime import datetime

from app.services.conversation_recorder_service import create_conversation, get_conversation_history
from app.database.models import Message
from app.database.schemas import MessageCreate

class TestCreateConversation:
    """Test create_conversation function."""
    
    @pytest.fixture
    def mock_db(self):
        """Create mock database session."""
        return Mock()
    
    @pytest.fixture
    def message_create(self):
        """Create a MessageCreate schema."""
        return MessageCreate(
            conversation_id="conv_123",
            role="user",
            content="Hello, how are you?",
            model="gpt-3.5-turbo",
            token_counts=15,  # int, not dict
            metadata_={"session_id": "session_001"}
        )
    
    def test_create_conversation_success(self, mock_db, message_create):
        """Test successful conversation creation."""
        mock_db.add = Mock()
        mock_db.commit = Mock()
        mock_db.refresh = Mock()
        
        result = create_conversation(mock_db, message_create)
        
        # Verify database operations
        mock_db.add.assert_called_once()
        mock_db.commit.assert_called_once()
        mock_db.refresh.assert_called_once()
        
        # Verify the added message
        added_message = mock_db.add.call_args[0][0]
        assert added_message.conversation_id == "conv_123"
        assert added_message.role == "user"
        assert added_message.content == "Hello, how are you?"
        assert added_message.model == "gpt-3.5-turbo"
        assert added_message.token_counts == 15
    
    def test_create_conversation_with_assistant_role(self, mock_db):
        """Test creating conversation with assistant role."""
        message_create = MessageCreate(
            conversation_id="conv_456",
            role="assistant",
            content="I'm doing great, thanks!",
            model="gpt-4",
            token_counts=23,
            metadata_={}
        )
        
        result = create_conversation(mock_db, message_create)
        
        added_message = mock_db.add.call_args[0][0]
        assert added_message.role == "assistant"
        assert added_message.model == "gpt-4"
    
    def test_create_conversation_with_empty_metadata(self, mock_db):
        """Test creating conversation with empty metadata."""
        message_create = MessageCreate(
            conversation_id="conv_789",
            role="user",
            content="Test message",
            model="gpt-3.5-turbo",
            token_counts=10,
            metadata_={}
        )
        
        create_conversation(mock_db, message_create)
        
        added_message = mock_db.add.call_args[0][0]
        assert added_message.metadata_ == {}
    
    def test_create_conversation_default_token_counts(self, mock_db):
        """Test creating conversation with default token_counts."""
        message_create = MessageCreate(
            conversation_id="conv_101",
            role="user",
            content="Test",
            model="gpt-3.5-turbo"
        )
        
        create_conversation(mock_db, message_create)
        
        added_message = mock_db.add.call_args[0][0]
        assert added_message.token_counts == 0

class TestGetConversationHistory:
    """Test get_conversation_history function."""
    
    @pytest.fixture
    def mock_db(self):
        """Create mock database session."""
        return Mock()
    
    @pytest.fixture
    def mock_messages(self):
        """Create mock messages."""
        msg1 = Mock(spec=Message)
        msg1.id = 1
        msg1.conversation_id = "conv_123"
        msg1.role = "user"
        msg1.content = "Hello"
        msg1.timestamp = datetime(2024, 1, 1, 10, 0, 0)
        
        msg2 = Mock(spec=Message)
        msg2.id = 2
        msg2.conversation_id = "conv_123"
        msg2.role = "assistant"
        msg2.content = "Hi there!"
        msg2.timestamp = datetime(2024, 1, 1, 10, 0, 1)
        
        return [msg1, msg2]
    
    def test_get_conversation_history(self, mock_db, mock_messages):
        """Test getting conversation history."""
        mock_db.query.return_value.all.return_value = mock_messages
        
        history = get_conversation_history(mock_db)
        
        # Verify database query
        mock_db.query.assert_called_once_with(Message)
        mock_db.query.return_value.all.assert_called_once()
        
        # Verify results
        assert len(history) == 2
        assert history[0].content == "Hello"
        assert history[1].content == "Hi there!"
    
    def test_get_conversation_history_empty(self, mock_db):
        """Test getting empty conversation history."""
        mock_db.query.return_value.all.return_value = []
        
        history = get_conversation_history(mock_db)
        
        assert history == []
        mock_db.query.assert_called_once_with(Message)
    
    def test_get_conversation_history_single_message(self, mock_db):
        """Test getting conversation history with single message."""
        mock_message = Mock(spec=Message)
        mock_message.id = 1
        mock_message.content = "Only message"
        
        mock_db.query.return_value.all.return_value = [mock_message]
        
        history = get_conversation_history(mock_db)
        
        assert len(history) == 1
        assert history[0].content == "Only message"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
