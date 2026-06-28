import pytest
import json
from unittest.mock import Mock, patch
from datetime import datetime

from app.workers.extraction_worker import extract_memories, get_unprocessed_messages

class TestGetUnprocessedMessages:
    """Test get_unprocessed_messages function."""
    
    def test_get_unprocessed_messages(self):
        """Test getting unprocessed messages."""
        mock_db = Mock()
        mock_query = Mock()
        mock_db.query.return_value.order_by.return_value.limit.return_value.all.return_value = []
        
        result = get_unprocessed_messages(mock_db)
        
        assert result == []
        mock_db.query.return_value.order_by.return_value.limit.return_value.all.assert_called_once()
    
    def test_get_unprocessed_messages_with_limit(self):
        """Test getting unprocessed messages with custom limit."""
        mock_db = Mock()
        mock_query = Mock()
        mock_db.query.return_value.order_by.return_value.limit.return_value.all.return_value = []
        
        result = get_unprocessed_messages(mock_db, limit=10)
        
        mock_db.query.return_value.order_by.return_value.limit.assert_called_with(10)

class TestExtractMemories:
    """Test extract_memories function."""
    
    @pytest.fixture
    def mock_messages(self):
        """Create mock messages."""
        msg1 = Mock()
        msg1.role = "user"
        msg1.content = "I really like dark mode on my phone"
        msg1.id = 1
        msg1.conversation_id = 100
        
        msg2 = Mock()
        msg2.role = "assistant"
        msg2.content = "Dark mode can reduce eye strain"
        msg2.id = 2
        msg2.conversation_id = 100
        
        return [msg1, msg2]
    
    @pytest.fixture
    def mock_db(self):
        """Create mock database session."""
        return Mock()
    
    @patch('app.workers.extraction_worker.requests.post')
    def test_extract_memories_success(self, mock_post, mock_messages, mock_db):
        """Test successful memory extraction."""
        # Mock the LiteLLM response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [{
                "message": {
                    "content": json.dumps({
                        "facts": ["User prefers dark mode"],
                        "preferences": ["User likes dark mode on phone"],
                        "projects": [],
                        "tasks": [],
                        "architecture": [],
                        "decisions": [],
                        "issues": []
                    })
                }
            }]
        }
        mock_post.return_value = mock_response
        
        # Call the function
        extract_memories(mock_messages, mock_db)
        
        # Verify requests.post was called
        mock_post.assert_called_once()
        
        # Verify the payload structure
        call_args = mock_post.call_args
        assert call_args.kwargs["json"]["model"] == "Qwopus3.6-27B-Coder-MTP-Q5_K_M"
        
        # Verify memories were added to db
        assert mock_db.add.call_count == 2  # 2 memories added
        mock_db.commit.assert_called_once()
    
    @patch('app.workers.extraction_worker.requests.post')
    def test_extract_memories_no_messages(self, mock_post, mock_db):
        """Test extraction with no messages."""
        extract_memories([], mock_db)
        
        # Should not make any API calls
        mock_post.assert_not_called()
    
    @patch('app.workers.extraction_worker.requests.post')
    def test_extract_memories_invalid_json(self, mock_post, mock_messages, mock_db):
        """Test extraction with invalid JSON response."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [{
                "message": {
                    "content": "not json"
                }
            }]
        }
        mock_post.return_value = mock_response
        
        extract_memories(mock_messages, mock_db)
        
        # Should not add any memories
        mock_db.add.assert_not_called()
        mock_db.commit.assert_not_called()
    
    @patch('app.workers.extraction_worker.requests.post')
    def test_extract_memories_http_error(self, mock_post, mock_messages, mock_db):
        """Test extraction with HTTP error."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.text = "Server error"
        mock_post.return_value = mock_response
        
        extract_memories(mock_messages, mock_db)
        
        # Should not add any memories
        mock_db.add.assert_not_called()
        mock_db.commit.assert_not_called()
    
    @patch('app.workers.extraction_worker.requests.post')
    def test_extract_memories_exception(self, mock_post, mock_messages, mock_db):
        """Test extraction with exception."""
        mock_post.side_effect = Exception("Network error")
        
        extract_memories(mock_messages, mock_db)
        
        # Should not add any memories
        mock_db.add.assert_not_called()
        mock_db.commit.assert_not_called()

class TestExtractMemoriesWithQdrant:
    """Test extract_memories with Qdrant integration."""
    
    @pytest.fixture
    def mock_messages(self):
        """Create mock messages."""
        msg1 = Mock()
        msg1.role = "user"
        msg1.content = "I really like dark mode on my phone"
        msg1.id = 1
        msg1.conversation_id = 100
        
        return [msg1]
    
    @pytest.fixture
    def mock_db(self):
        """Create mock database session."""
        return Mock()
    
    @patch('app.workers.extraction_worker.requests.post')
    @patch('app.workers.extraction_worker.get_qdrant_client')
    @patch('app.workers.extraction_worker.store_memory')
    def test_extract_memories_stores_in_qdrant(self, mock_store_memory, mock_get_qdrant_client, mock_post, mock_messages, mock_db):
        """Test that memories are stored in both SQL and Qdrant."""
        # Mock the LiteLLM response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [{
                "message": {
                    "content": json.dumps({
                        "facts": ["User prefers dark mode"],
                        "preferences": [],
                        "projects": [],
                        "tasks": [],
                        "architecture": [],
                        "decisions": [],
                        "issues": []
                    })
                }
            }]
        }
        mock_post.return_value = mock_response
        
        # Mock Qdrant client
        mock_client = Mock()
        mock_get_qdrant_client.return_value = mock_client
        
        # Track added memories
        added_memories = []
        def add_side_effect(memory):
            added_memories.append(memory)
            memory.id = 1  # Assign ID after add
        mock_db.add.side_effect = add_side_effect
        mock_db.commit = Mock()
        mock_db.refresh = Mock()
        
        # Call the function
        extract_memories(mock_messages, mock_db)
        
        # Verify store_memory was called
        assert mock_store_memory.call_count == 1
        
        # Verify Qdrant client was obtained
        mock_get_qdrant_client.assert_called_once()
        
        # Verify SQL was committed
        mock_db.commit.assert_called_once()

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
