import pytest
import json
from unittest.mock import Mock, patch, MagicMock

from app.services.qdrant_service import (
    get_qdrant_client,
    ensure_collection,
    generate_embedding,
    store_memory,
    search_memories,
    deduplicate_memories,
    COLLECTION_NAME,
)

class TestGetQdrantClient:
    """Test get_qdrant_client function."""
    
    @patch('app.services.qdrant_service.QdrantClient')
    def test_get_qdrant_client(self, mock_qdrant_client):
        """Test creating a Qdrant client."""
        client = get_qdrant_client()
        
        # Verify QdrantClient was called with correct parameters
        mock_qdrant_client.assert_called_once_with(host="localhost", port=6333)

class TestEnsureCollection:
    """Test ensure_collection function."""
    
    @patch('app.services.qdrant_service.QdrantClient')
    def test_ensure_collection_creates_if_missing(self, mock_qdrant_client):
        """Test creating collection when it doesn't exist."""
        mock_client = Mock()
        mock_client.get_collections.return_value.collections = []  # Empty collections
        
        ensure_collection(mock_client)
        
        mock_client.get_collections.assert_called_once()
        mock_client.create_collection.assert_called_once()
    
    @patch('app.services.qdrant_service.QdrantClient')
    def test_ensure_collection_skips_if_exists(self, mock_qdrant_client):
        """Test skipping creation when collection already exists."""
        mock_client = Mock()
        existing_collection = Mock()
        existing_collection.name = COLLECTION_NAME
        mock_client.get_collections.return_value.collections = [existing_collection]
        
        ensure_collection(mock_client)
        
        mock_client.get_collections.assert_called_once()
        mock_client.create_collection.assert_not_called()

class TestGenerateEmbedding:
    """Test generate_embedding function."""
    
    @patch('app.services.qdrant_service.OpenAI')
    def test_generate_embedding_success(self, mock_openai_class):
        """Test successful embedding generation."""
        # Mock OpenAI client
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        
        # Mock the embedding response
        mock_response = Mock()
        mock_response.data = [Mock()]
        mock_response.data[0].embedding = [0.1, 0.2, 0.3]
        mock_client.embeddings.create.return_value = mock_response
        
        # Generate embedding
        embedding = generate_embedding("test text")
        
        assert embedding == [0.1, 0.2, 0.3]
        mock_client.embeddings.create.assert_called_once()
        
        # Verify the call parameters
        call_args = mock_client.embeddings.create.call_args
        assert call_args.kwargs["model"] == "bge-small-en"
        assert call_args.kwargs["input"] == "test text"
    
    @patch('app.services.qdrant_service.OpenAI')
    def test_generate_embedding_empty_text(self, mock_openai_class):
        """Test embedding generation with empty text."""
        mock_client = Mock()
        mock_openai_class.return_value = mock_client
        
        mock_response = Mock()
        mock_response.data = [Mock()]
        mock_response.data[0].embedding = [0.0] * 384
        mock_client.embeddings.create.return_value = mock_response
        
        embedding = generate_embedding("")
        
        assert len(embedding) == 384

class TestStoreMemory:
    """Test store_memory function."""
    
    @patch('app.services.qdrant_service.generate_embedding')
    def test_store_memory_success(self, mock_generate_embedding):
        """Test successful memory storage."""
        mock_client = Mock()
        mock_generate_embedding.return_value = [0.1] * 384
        
        memory_id = 123
        text = "User prefers dark mode"
        metadata = {"user_id": "user1", "confidence": "high"}
        
        store_memory(mock_client, memory_id, text, metadata)
        
        mock_generate_embedding.assert_called_once_with(text)
        mock_client.upsert.assert_called_once()
        
        # Verify the upsert call
        call_args = mock_client.upsert.call_args
        assert call_args.kwargs["collection_name"] == COLLECTION_NAME
        assert len(call_args.kwargs["points"]) == 1
        
        point = call_args.kwargs["points"][0]
        assert point.id == memory_id
        assert len(point.vector) == 384
        assert point.payload == metadata
    
    @patch('app.services.qdrant_service.generate_embedding')
    def test_store_memory_with_empty_metadata(self, mock_generate_embedding):
        """Test storing memory with empty metadata."""
        mock_client = Mock()
        mock_generate_embedding.return_value = [0.1] * 384
        
        store_memory(mock_client, 456, "Test memory", {})
        
        mock_client.upsert.assert_called_once()
    
    @patch('app.services.qdrant_service.generate_embedding')
    def test_store_memory_embedding_failure(self, mock_generate_embedding):
        """Test storing memory when embedding generation fails."""
        mock_client = Mock()
        mock_generate_embedding.side_effect = Exception("Embedding failed")
        
        with pytest.raises(Exception) as excinfo:
            store_memory(mock_client, 789, "Test memory", {})
        
        assert "Embedding failed" in str(excinfo.value)
        mock_client.upsert.assert_not_called()

class TestSearchMemories:
    """Test search_memories function."""
    
    @patch('app.services.qdrant_service.generate_embedding')
    def test_search_memories_success(self, mock_generate_embedding):
        """Test successful memory search."""
        mock_client = Mock()
        mock_generate_embedding.return_value = [0.1] * 384
        
        # Mock search results
        result1 = Mock()
        result1.payload = {"text": "Memory 1", "user_id": "user1"}
        result2 = Mock()
        result2.payload = {"text": "Memory 2", "user_id": "user2"}
        mock_client.search.return_value = [result1, result2]
        
        query = "dark mode preference"
        results = search_memories(mock_client, query)
        
        mock_generate_embedding.assert_called_once_with(query)
        mock_client.search.assert_called_once()
        
        assert len(results) == 2
        assert results[0] == {"text": "Memory 1", "user_id": "user1"}
        assert results[1] == {"text": "Memory 2", "user_id": "user2"}
    
    @patch('app.services.qdrant_service.generate_embedding')
    def test_search_memories_with_custom_limit(self, mock_generate_embedding):
        """Test memory search with custom limit."""
        mock_client = Mock()
        mock_generate_embedding.return_value = [0.1] * 384
        mock_client.search.return_value = []
        
        search_memories(mock_client, "test query", limit=10)
        
        call_args = mock_client.search.call_args
        assert call_args.kwargs["limit"] == 10
    
    @patch('app.services.qdrant_service.generate_embedding')
    def test_search_memories_empty_results(self, mock_generate_embedding):
        """Test memory search with no results."""
        mock_client = Mock()
        mock_generate_embedding.return_value = [0.1] * 384
        mock_client.search.return_value = []
        
        results = search_memories(mock_client, "nonexistent query")
        
        assert results == []
    
    @patch('app.services.qdrant_service.generate_embedding')
    def test_search_memories_embedding_failure(self, mock_generate_embedding):
        """Test memory search when embedding generation fails."""
        mock_client = Mock()
        mock_generate_embedding.side_effect = Exception("Embedding failed")
        
        with pytest.raises(Exception) as excinfo:
            search_memories(mock_client, "test query")
        
        assert "Embedding failed" in str(excinfo.value)

class TestDeduplicateMemories:
    """Test deduplicate_memories function."""
    
    def test_deduplicate_memories_stubs(self):
        """Test that deduplicate_memories is implemented as a stub."""
        mock_client = Mock()
        
        # Should not raise any exceptions (it's a stub)
        result = deduplicate_memories(mock_client)
        
        assert result is None
        mock_client.assert_not_called()

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
