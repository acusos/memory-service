import pytest
from unittest.mock import Mock, patch
from datetime import datetime, timedelta

from app.services.retrieval_service import get_context

class TestGetContext:
    """Test get_context function."""
    
    @pytest.fixture
    def mock_db(self):
        """Create mock database session."""
        return Mock()
    
    @pytest.fixture
    def mock_messages(self):
        """Create mock messages."""
        msg1 = Mock()
        msg1.role = "user"
        msg1.content = "What's the status of the project?"
        msg1.timestamp = datetime.utcnow() - timedelta(hours=2)
        
        msg2 = Mock()
        msg2.role = "assistant"
        msg2.content = "The project is on track."
        msg2.timestamp = datetime.utcnow() - timedelta(hours=1)
        
        return [msg1, msg2]
    
    @patch('app.services.retrieval_service.get_qdrant_client')
    @patch('app.services.retrieval_service.search_memories')
    def test_get_context_with_question(self, mock_search_memories, mock_get_qdrant_client, mock_db):
        """Test getting context with a question."""
        # Mock Qdrant client and search results
        mock_client = Mock()
        mock_get_qdrant_client.return_value = mock_client
        mock_search_memories.return_value = [{"text": "User prefers dark mode"}]
        
        context = get_context(question="What are my preferences?", db=mock_db)
        
        # Verify Qdrant was called
        mock_get_qdrant_client.assert_called_once()
        mock_search_memories.assert_called_once_with(mock_client, "What are my preferences?")
        
        # Verify context
        assert context["relevant_memories"] == [{"text": "User prefers dark mode"}]
        assert context["outstanding_tasks"] == []
        assert context["recent_work"] == []
    
    @patch('app.services.retrieval_service.get_qdrant_client')
    @patch('app.services.retrieval_service.search_memories')
    def test_get_context_without_question(self, mock_search_memories, mock_get_qdrant_client, mock_db):
        """Test getting context without a question."""
        context = get_context(db=mock_db)
        
        # Verify Qdrant was NOT called
        mock_get_qdrant_client.assert_not_called()
        mock_search_memories.assert_not_called()
        
        # Verify context
        assert context["relevant_memories"] == []
    
    @patch('app.services.retrieval_service.get_qdrant_client')
    @patch('app.services.retrieval_service.search_memories')
    def test_get_context_with_conversation_id(self, mock_search_memories, mock_get_qdrant_client, mock_db, mock_messages):
        """Test getting context with a conversation ID."""
        mock_client = Mock()
        mock_get_qdrant_client.return_value = mock_client
        
        # Mock database query
        mock_db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = mock_messages
        
        context = get_context(conversation_id="conv_123", db=mock_db)
        
        # Verify database was queried
        mock_db.query.assert_called()
        
        # Verify recent_work contains the messages
        assert len(context["recent_work"]) == 2
        assert context["recent_work"][0]["role"] == "user"
        assert context["recent_work"][1]["role"] == "assistant"
    
    @patch('app.services.retrieval_service.get_qdrant_client')
    @patch('app.services.retrieval_service.search_memories')
    def test_get_context_with_both_question_and_conversation_id(self, mock_search_memories, mock_get_qdrant_client, mock_db, mock_messages):
        """Test getting context with both question and conversation ID."""
        mock_client = Mock()
        mock_get_qdrant_client.return_value = mock_client
        mock_search_memories.return_value = [{"text": "User likes coding"}]
        
        # Mock database query
        mock_db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = mock_messages
        
        context = get_context(
            conversation_id="conv_123",
            question="What do I like?",
            db=mock_db
        )
        
        # Verify both Qdrant and DB were called
        mock_get_qdrant_client.assert_called_once()
        mock_search_memories.assert_called_once()
        mock_db.query.assert_called()
        
        # Verify context has both memories and recent work
        assert context["relevant_memories"] == [{"text": "User likes coding"}]
        assert len(context["recent_work"]) == 2
    
    @patch('app.services.retrieval_service.get_qdrant_client')
    @patch('app.services.retrieval_service.search_memories')
    def test_get_context_no_relevant_memories(self, mock_search_memories, mock_get_qdrant_client, mock_db):
        """Test getting context when no relevant memories are found."""
        mock_client = Mock()
        mock_get_qdrant_client.return_value = mock_client
        mock_search_memories.return_value = []
        
        context = get_context(question="What do I like?", db=mock_db)
        
        assert context["relevant_memories"] == []
    
    @patch('app.services.retrieval_service.get_qdrant_client')
    @patch('app.services.retrieval_service.search_memories')
    def test_get_context_content_truncation(self, mock_search_memories, mock_get_qdrant_client, mock_db):
        """Test that message content is truncated."""
        long_content = "A" * 300  # 300 character content
        
        msg = Mock()
        msg.role = "user"
        msg.content = long_content
        msg.timestamp = datetime.utcnow() - timedelta(hours=1)
        
        mock_client = Mock()
        mock_get_qdrant_client.return_value = mock_client
        
        mock_db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = [msg]
        
        context = get_context(conversation_id="conv_123", db=mock_db)
        
        # Verify content is truncated to 200 characters
        assert len(context["recent_work"][0]["content"]) == 200
    
    @patch('app.services.retrieval_service.get_qdrant_client')
    @patch('app.services.retrieval_service.search_memories')
    def test_get_context_empty_conversation(self, mock_search_memories, mock_get_qdrant_client, mock_db):
        """Test getting context for an empty conversation."""
        mock_client = Mock()
        mock_get_qdrant_client.return_value = mock_client
        
        # Mock database query returning empty list
        mock_db.query.return_value.filter.return_value.order_by.return_value.limit.return_value.all.return_value = []
        
        context = get_context(conversation_id="conv_empty", db=mock_db)
        
        assert context["recent_work"] == []
    
    @patch('app.services.retrieval_service.get_qdrant_client')
    @patch('app.services.retrieval_service.search_memories')
    def test_get_context_returns_all_fields(self, mock_search_memories, mock_get_qdrant_client, mock_db):
        """Test that all context fields are present."""
        mock_client = Mock()
        mock_get_qdrant_client.return_value = mock_client
        
        context = get_context(question="test", db=mock_db)
        
        assert "relevant_memories" in context
        assert "outstanding_tasks" in context
        assert "architecture" in context
        assert "recent_work" in context
        assert "known_decisions" in context

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
